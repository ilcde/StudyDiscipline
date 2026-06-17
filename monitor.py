"""
monitor.py — Background thread giám sát Window Title và Processes
"""

import threading
import time
import psutil
import win32gui
import win32process
import win32con
import pyautogui
import subprocess
import uiautomation as auto
import re
from config_manager import (
    load_config, get_allowlist, get_game_processes,
    get_interval, get_distraction_timeout
)

# Tên process của các trình duyệt phổ biến
BROWSER_PROCESSES = {
    "chrome.exe",
    "msedge.exe",
    "firefox.exe",
    "brave.exe",
    "opera.exe",
    "vivaldi.exe",
    "chromium.exe",
}


def _get_active_window_info():
    """
    Trả về (hwnd, title, exe_name) của cửa sổ đang active.
    exe_name là tên file .exe (lowercase).
    """
    try:
        hwnd = win32gui.GetForegroundWindow()
        if hwnd == 0:
            return None, "", ""

        title = win32gui.GetWindowText(hwnd)

        # Lấy tên process từ hwnd
        _, pid = win32process.GetWindowThreadProcessId(hwnd)
        try:
            proc = psutil.Process(pid)
            exe_name = proc.name().lower()
        except (psutil.NoSuchProcess, psutil.AccessDenied):
            exe_name = ""

        return hwnd, title, exe_name
    except Exception as e:
        print(f"[Monitor] _get_active_window_info error: {e}")
        return None, "", ""


def _is_browser(exe_name: str) -> bool:
    return exe_name in BROWSER_PROCESSES


def _get_browser_url(hwnd: int) -> str:
    """Quét thanh Address Bar của trình duyệt (Chrome/Edge) để lấy URL thực tế."""
    try:
        # Tăng timeout một chút để uiautomation có thời gian lấy dữ liệu
        auto.SetGlobalSearchTimeout(0.5)
        win = auto.WindowControl(searchDepth=1, handle=hwnd)
        
        # Tăng maxDepth lên 8 để vét sâu hơn nếu Chrome design thay đổi
        for control, _ in auto.WalkControl(win, maxDepth=8):
            if control.ControlType == auto.ControlType.EditControl:
                val = control.GetValuePattern().Value
                if val:
                    return val
    except Exception as e:
        print(f"[Monitor] Lỗi quét URL: {e}")
    finally:
        # Khôi phục timeout
        auto.SetGlobalSearchTimeout(10.0)
    return ""


def normalize_url(url_string: str) -> str:
    """Xóa bỏ các tiền tố http://, https://, www. và làm sạch chuỗi."""
    if not url_string:
        return ""
    clean = url_string.lower().strip()
    # Dùng regex xóa tiền tố
    clean = re.sub(r'^(https?://)?(www\.)?', '', clean)
    return clean


def _url_matches_allowlist(url: str, title: str, allowlist: list) -> bool:
    """True nếu URL hoặc Title chứa domain/url được phép (case-insensitive)."""
    # Bước 1: Guard clauses cho trạng thái rỗng / tab mới
    if url is None or not url.strip():
        return True
        
    cleaned_current = normalize_url(url)
    
    # Bỏ qua các trang New Tab hoặc about:blank
    safe_patterns = ["chrome://newtab", "edge://newtab", "about:blank", "newtab"]
    if any(p in cleaned_current for p in safe_patterns):
        return True
        
    # Bước 2: Kiểm tra domain bằng vòng lặp allowlist
    for domain in allowlist:
        cleaned_domain = normalize_url(domain)
        if not cleaned_domain:
            continue
            
        # Nếu TÌM THẤY một domain khớp -> Bỏ qua
        if cleaned_domain in cleaned_current:
            return True
            
    #KHÔNG THẤY domain nào khớp -> Bắt buộc Block
    return False


def _kill_game_processes(game_list: list) -> list:
    """
    Kiểm tra danh sách process đang chạy, kill nếu trùng game_list.
    Trả về danh sách tên process đã bị kill.
    """
    killed = []
    game_set = {g.lower().strip() for g in game_list}
    for proc in psutil.process_iter(["pid", "name"]):
        try:
            pname = proc.info["name"].lower()
            if pname in game_set:
                proc.kill()
                killed.append(proc.info["name"])
                print(f"[Monitor] Killed game process: {proc.info['name']}")
        except (psutil.NoSuchProcess, psutil.AccessDenied, psutil.ZombieProcess):
            pass
    return killed


def _close_browser_tab():
    """Gửi Ctrl+W để đóng tab trình duyệt hiện tại."""
    try:
        pyautogui.hotkey("ctrl", "w")
        time.sleep(0.3)
    except Exception as e:
        print(f"[Monitor] _close_browser_tab error: {e}")


class DisciplineMonitor(threading.Thread):
    """
    Background daemon thread giám sát cửa sổ và processes.

    Callbacks (được gọi từ thread này, cần thread-safe khi dùng với tkinter):
        on_violation(type: str, detail: str)
            type = "browser_blocked"  → tab trình duyệt không hợp lệ
            type = "game_killed"      → game process đã bị kill
            type = "distraction"      → mất tập trung > timeout
        on_status(current_title: str, is_safe: bool)
            Cập nhật trạng thái cho UI mỗi chu kỳ
    """

    def __init__(self, on_violation=None, on_status=None):
        super().__init__(daemon=True)
        self.on_violation = on_violation or (lambda t, d: None)
        self.on_status = on_status or (lambda title, safe: None)

        self._running = threading.Event()
        self._running.set()

        self.strict_mode = False

        self._distraction_start: float | None = None  # Thời điểm bắt đầu mất tập trung
        self._last_violation_time: float = 0          # Tránh spam callback
        self._overlay_cooldown: float = 0             # Chống spam overlay

    def stop(self):
        self._running.clear()

    def set_strict_mode(self, active: bool):
        self.strict_mode = active

    def run(self):
        print("[Monitor] Background monitor started.")
        # Khởi tạo COM để dùng uiautomation trong luồng phụ
        import pythoncom
        pythoncom.CoInitialize()
        
        while self._running.is_set():
            try:
                self._cycle()
            except Exception as e:
                print(f"[Monitor] Cycle error: {e}")

            interval = get_interval()
            # Chia nhỏ sleep để stop() phản hồi nhanh hơn
            for _ in range(interval * 10):
                if not self._running.is_set():
                    break
                time.sleep(0.1)

        print("[Monitor] Background monitor stopped.")

    def _cycle(self):
        cfg = load_config()
        # Lưu ý: sửa lại đúng key được lưu trong config.json là allowlist_urls
        allowlist = cfg.get("allowlist_urls", [])
        game_list = cfg.get("game_processes", [])
        distraction_timeout = cfg.get("distraction_timeout_seconds", 60)

        # ── 1. Game Killer ────────────────────────────────────────────────────
        killed = _kill_game_processes(game_list)
        for name in killed:
            self.on_violation("game_killed", name)

        # ── 1.5. Strict Mode Anti Task Manager ──────────────────────────────
        if self.strict_mode:
            killed_tm = _kill_game_processes(["taskmgr.exe"])
            for name in killed_tm:
                self.on_violation("game_killed", "Task Manager (Strict Mode Đang Bật)")

        # ── 2. Active Window Check ────────────────────────────────────────────
        hwnd, title, exe_name = _get_active_window_info()

        is_safe = False

        if not title or exe_name in ("", "explorer.exe"):
            # Desktop / File Explorer / unknown — mất tập trung
            is_safe = False
        elif _is_browser(exe_name):
            # Cửa sổ đang mở là trình duyệt
            url = _get_browser_url(hwnd)
            
            # Dọn dẹp mảng Allowlist: Xóa bỏ khoảng trắng thừa và loại bỏ chuỗi rỗng
            clean_allowlist = [item.strip() for item in allowlist if item.strip() != ""]
            
            if _url_matches_allowlist(url, title, clean_allowlist):
                is_safe = True
                self._distraction_start = None
            else:
                is_safe = False
                now = time.time()
                # Ghi Log
                if now - self._last_violation_time > 10:   # Cooldown ghi log/callback 10s
                    self._last_violation_time = now
                    violation_detail = url if url else title
                    self.on_violation("browser_blocked", violation_detail)
                
                # BẮT BUỘC BLOCK (Gửi Ctrl+W ngay lập tức, bỏ qua cooldown 10s)
                _close_browser_tab()
        else:
            # Cửa sổ không phải trình duyệt — vẫn tính là an toàn
            # (người dùng đang dùng app học, IDE, PDF viewer, v.v.)
            is_safe = True
            self._distraction_start = None

        # ── 3. Distraction Timeout ────────────────────────────────────────────
        if not is_safe:
            if self._distraction_start is None:
                self._distraction_start = time.time()
            else:
                elapsed = time.time() - self._distraction_start
                now = time.time()
                if elapsed >= distraction_timeout and (now - self._overlay_cooldown) > 30:
                    self._overlay_cooldown = now
                    self.on_violation(
                        "distraction",
                        f"Mất tập trung {int(elapsed)}s tại: '{title}'"
                    )
        else:
            self._distraction_start = None

        self.on_status(title, is_safe)
