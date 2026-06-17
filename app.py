"""
app.py — Giao diện chính CustomTkinter cho Study Discipline Monitor
"""

import customtkinter as ctk
import tkinter as tk
from tkinter import messagebox
import threading
import time
import sys
import os
import pystray
from PIL import Image

from config_manager import (
    load_config, save_config,
    get_allowlist, set_allowlist,
    get_game_processes, set_game_processes,
    get_startup_enabled, set_startup_enabled
)
from monitor import DisciplineMonitor
from overlay import WarningOverlay


def _resource_path(filename: str) -> str:
    """
    Return the absolute path to a bundled resource.
    - When running as a PyInstaller --onefile exe: data files are extracted
      to sys._MEIPASS (a temp dir). We look there first.
    - When running as a plain .py script: look next to the script file.
    """
    if getattr(sys, 'frozen', False):
        # Bundled exe: look in the extraction temp dir AND next to the exe
        meipass = getattr(sys, '_MEIPASS', '')
        candidate = os.path.join(meipass, filename)
        if os.path.exists(candidate):
            return candidate
        # Fallback to directory of the exe itself
        return os.path.join(os.path.dirname(sys.executable), filename)
    # Plain script mode
    return os.path.join(os.path.dirname(os.path.abspath(__file__)), filename)

# ── Cấu hình giao diện toàn cục ──────────────────────────────────────────────
ctk.set_appearance_mode("dark")
ctk.set_default_color_theme("blue")

# ── Mã thoát khẩn cấp (Emergency Exit Code) ─────────────────────────────────
# Khi gõ chuỗi ký tự này vào cửa sổ chính sẽ tắt Strict Mode ngay lập tức.
# Bạn có thể đổi thành bất kỳ chuỗi nào (tối đa 10 ký tự).
# QUAN TRỌNG: Không chia sẻ mã này để tránh người khác tắt chế độ học của bạn!
SECRET_EXIT_CODE = list("admin")  # ← ĐỔI MÃ NÀY THÀNH MÃ CỦA BẠN

# Màu sắc chủ đạo
CLR_BG      = "#1a1a2e"
CLR_PANEL   = "#16213e"
CLR_ACCENT  = "#0f3460"
CLR_GREEN   = "#00b894"
CLR_RED     = "#e17055"
CLR_YELLOW  = "#fdcb6e"
CLR_TEXT    = "#dfe6e9"
CLR_SUBTEXT = "#636e72"


class LogPanel(ctk.CTkFrame):
    """Panel hiển thị nhật ký hoạt động (log)."""

    def __init__(self, master, **kwargs):
        super().__init__(master, fg_color=CLR_PANEL, corner_radius=12, **kwargs)

        header = ctk.CTkLabel(
            self, text="📋 Nhật Ký Hoạt Động",
            font=ctk.CTkFont("Segoe UI", 14, "bold"),
            text_color=CLR_TEXT
        )
        header.pack(anchor="w", padx=12, pady=(10, 4))

        self.textbox = ctk.CTkTextbox(
            self, height=140,
            font=ctk.CTkFont("Consolas", 11),
            fg_color="#0d0d1a",
            text_color=CLR_TEXT,
            state="disabled"
        )
        self.textbox.pack(fill="both", expand=True, padx=8, pady=(0, 8))

    def log(self, message: str, color_tag: str = "normal"):
        timestamp = time.strftime("%H:%M:%S")
        entry = f"[{timestamp}]  {message}\n"
        self.textbox.configure(state="normal")
        self.textbox.insert("end", entry)
        self.textbox.see("end")
        self.textbox.configure(state="disabled")


class StatusBar(ctk.CTkFrame):
    """Thanh trạng thái ở dưới cùng."""

    def __init__(self, master, **kwargs):
        super().__init__(master, fg_color=CLR_ACCENT, height=36, corner_radius=0, **kwargs)
        self.pack_propagate(False)

        self.status_dot = ctk.CTkLabel(self, text="●", font=ctk.CTkFont("Segoe UI", 18), text_color=CLR_SUBTEXT)
        self.status_dot.pack(side="left", padx=(10, 4))

        self.status_label = ctk.CTkLabel(
            self, text="Giám sát chưa bắt đầu",
            font=ctk.CTkFont("Segoe UI", 11),
            text_color=CLR_TEXT
        )
        self.status_label.pack(side="left")

        self.window_label = ctk.CTkLabel(
            self, text="",
            font=ctk.CTkFont("Segoe UI", 10),
            text_color=CLR_SUBTEXT
        )
        self.window_label.pack(side="right", padx=10)

    def set_monitoring(self, active: bool):
        if active:
            self.status_dot.configure(text_color=CLR_GREEN)
            self.status_label.configure(text="Đang giám sát")
        else:
            self.status_dot.configure(text_color=CLR_SUBTEXT)
            self.status_label.configure(text="Giám sát đã dừng")

    def set_window_info(self, title: str, is_safe: bool):
        short = title[:60] + "…" if len(title) > 60 else title
        color = CLR_GREEN if is_safe else CLR_RED
        self.window_label.configure(text=f"🖥 {short}", text_color=color)


# ── Tab Allowlist ─────────────────────────────────────────────────────────────

class AllowlistTab(ctk.CTkFrame):
    def __init__(self, master, app_ref, **kwargs):
        super().__init__(master, fg_color="transparent", **kwargs)
        self.app = app_ref
        self._build()

    def _build(self):
        # Header
        header_frame = ctk.CTkFrame(self, fg_color=CLR_PANEL, corner_radius=12)
        header_frame.pack(fill="x", padx=16, pady=(16, 8))

        ctk.CTkLabel(
            header_frame,
            text="✅  Danh Sách URL/Domain Được Phép",
            font=ctk.CTkFont("Segoe UI", 16, "bold"),
            text_color=CLR_GREEN
        ).pack(anchor="w", padx=14, pady=(10, 2))

        ctk.CTkLabel(
            header_frame,
            text="Nếu URL của trình duyệt CHỨA một trong các domain/URL này → được phép học.",
            font=ctk.CTkFont("Segoe UI", 11),
            text_color=CLR_SUBTEXT
        ).pack(anchor="w", padx=14, pady=(0, 10))

        # Input area
        input_frame = ctk.CTkFrame(self, fg_color="transparent")
        input_frame.pack(fill="x", padx=16, pady=4)

        self.entry = ctk.CTkEntry(
            input_frame,
            placeholder_text="Nhập URL/Domain (VD: github.com...)",
            font=ctk.CTkFont("Segoe UI", 13),
            height=38,
            corner_radius=8
        )
        self.entry.pack(side="left", fill="x", expand=True, padx=(0, 8))
        self.entry.bind("<Return>", lambda e: self.add_keyword())

        self.add_btn = ctk.CTkButton(
            input_frame, text="+ Thêm",
            font=ctk.CTkFont("Segoe UI", 12, "bold"),
            fg_color=CLR_GREEN, hover_color="#00a381",
            width=90, height=38, corner_radius=8,
            command=self.add_keyword
        )
        self.add_btn.pack(side="left")

        # List
        list_frame = ctk.CTkFrame(self, fg_color=CLR_PANEL, corner_radius=12)
        list_frame.pack(fill="both", expand=True, padx=16, pady=8)

        self.listbox = tk.Listbox(
            list_frame,
            bg="#0d0d1a", fg=CLR_TEXT,
            selectbackground=CLR_ACCENT,
            selectforeground="white",
            font=("Segoe UI", 12),
            relief="flat",
            bd=0,
            highlightthickness=0,
            activestyle="none"
        )
        self.listbox.pack(fill="both", expand=True, padx=8, pady=8)

        remove_btn = ctk.CTkButton(
            self, text="🗑  Xóa mục đã chọn",
            font=ctk.CTkFont("Segoe UI", 12),
            fg_color=CLR_RED, hover_color="#c0392b",
            height=36, corner_radius=8,
            command=self.remove_keyword
        )
        remove_btn.pack(padx=16, pady=(0, 16))

        self.refresh()

    def refresh(self):
        self.listbox.delete(0, tk.END)
        for kw in get_allowlist():
            self.listbox.insert(tk.END, f"  🔑  {kw}")

    def add_keyword(self):
        if not self.app.can_edit():
            return
        kw = self.entry.get().strip()
        if not kw:
            return
        kws = get_allowlist()
        if kw not in kws:
            kws.append(kw)
            set_allowlist(kws)
            self.app.log(f"✅ Đã thêm URL/Domain: {kw}")
        self.entry.delete(0, "end")
        self.refresh()

    def remove_keyword(self):
        if not self.app.can_edit():
            return
        sel = self.listbox.curselection()
        if not sel:
            return
        idx = sel[0]
        kws = get_allowlist()
        removed = kws.pop(idx)
        set_allowlist(kws)
        self.app.log(f"🗑 Đã xóa URL/Domain: {removed}")
        self.refresh()

    def lock(self, locked: bool):
        state = "disabled" if locked else "normal"
        self.add_btn.configure(state=state)
        self.entry.configure(state=state)


# ── Tab Game Killer ──────────────────────────────────────────────────────────

class GameKillerTab(ctk.CTkFrame):
    def __init__(self, master, app_ref, **kwargs):
        super().__init__(master, fg_color="transparent", **kwargs)
        self.app = app_ref
        self._build()

    def _build(self):
        header_frame = ctk.CTkFrame(self, fg_color=CLR_PANEL, corner_radius=12)
        header_frame.pack(fill="x", padx=16, pady=(16, 8))

        ctk.CTkLabel(
            header_frame,
            text="💀  Game Killer — Danh Sách Đen",
            font=ctk.CTkFont("Segoe UI", 16, "bold"),
            text_color=CLR_RED
        ).pack(anchor="w", padx=14, pady=(10, 2))

        ctk.CTkLabel(
            header_frame,
            text="Nếu phát hiện process này đang chạy → lập tức bị kill ngay.",
            font=ctk.CTkFont("Segoe UI", 11),
            text_color=CLR_SUBTEXT
        ).pack(anchor="w", padx=14, pady=(0, 10))

        input_frame = ctk.CTkFrame(self, fg_color="transparent")
        input_frame.pack(fill="x", padx=16, pady=4)

        self.entry = ctk.CTkEntry(
            input_frame,
            placeholder_text="Tên process (VD: league.exe, steam.exe)",
            font=ctk.CTkFont("Segoe UI", 13),
            height=38, corner_radius=8
        )
        self.entry.pack(side="left", fill="x", expand=True, padx=(0, 8))
        self.entry.bind("<Return>", lambda e: self.add_process())

        self.add_btn = ctk.CTkButton(
            input_frame, text="+ Thêm",
            font=ctk.CTkFont("Segoe UI", 12, "bold"),
            fg_color=CLR_RED, hover_color="#c0392b",
            width=90, height=38, corner_radius=8,
            command=self.add_process
        )
        self.add_btn.pack(side="left")

        list_frame = ctk.CTkFrame(self, fg_color=CLR_PANEL, corner_radius=12)
        list_frame.pack(fill="both", expand=True, padx=16, pady=8)

        self.listbox = tk.Listbox(
            list_frame,
            bg="#0d0d1a", fg="#ff7675",
            selectbackground=CLR_ACCENT,
            font=("Consolas", 12),
            relief="flat", bd=0,
            highlightthickness=0,
            activestyle="none"
        )
        self.listbox.pack(fill="both", expand=True, padx=8, pady=8)

        remove_btn = ctk.CTkButton(
            self, text="🗑  Xóa mục đã chọn",
            font=ctk.CTkFont("Segoe UI", 12),
            fg_color="#636e72", hover_color="#4a5568",
            height=36, corner_radius=8,
            command=self.remove_process
        )
        remove_btn.pack(padx=16, pady=(0, 16))

        self.refresh()

    def refresh(self):
        self.listbox.delete(0, tk.END)
        for p in get_game_processes():
            self.listbox.insert(tk.END, f"  ☠  {p}")

    def add_process(self):
        if not self.app.can_edit():
            return
        proc = self.entry.get().strip().lower()
        if not proc:
            return
        if not proc.endswith(".exe"):
            proc += ".exe"
        procs = get_game_processes()
        if proc not in procs:
            procs.append(proc)
            set_game_processes(procs)
            self.app.log(f"💀 Đã thêm vào danh sách đen: {proc}")
        self.entry.delete(0, "end")
        self.refresh()

    def remove_process(self):
        if not self.app.can_edit():
            return
        sel = self.listbox.curselection()
        if not sel:
            return
        idx = sel[0]
        procs = get_game_processes()
        removed = procs.pop(idx)
        set_game_processes(procs)
        self.app.log(f"🗑 Đã xóa khỏi danh sách đen: {removed}")
        self.refresh()

    def lock(self, locked: bool):
        state = "disabled" if locked else "normal"
        self.add_btn.configure(state=state)
        self.entry.configure(state=state)


# ── Tab Strict Mode ───────────────────────────────────────────────────────────

class StrictModeTab(ctk.CTkFrame):
    def __init__(self, master, app_ref, **kwargs):
        super().__init__(master, fg_color="transparent", **kwargs)
        self.app = app_ref
        self._countdown_job = None
        self._remaining_sec = 0
        self._build()

    def _build(self):
        # Header
        header = ctk.CTkFrame(self, fg_color=CLR_PANEL, corner_radius=12)
        header.pack(fill="x", padx=16, pady=(16, 8))

        ctk.CTkLabel(
            header,
            text="🔒  Chế Độ Khóa Chặt (Strict Mode)",
            font=ctk.CTkFont("Segoe UI", 16, "bold"),
            text_color=CLR_YELLOW
        ).pack(anchor="w", padx=14, pady=(10, 2))

        ctk.CTkLabel(
            header,
            text="Khi BẬT: nút đóng ứng dụng bị khóa, không thể sửa danh sách.",
            font=ctk.CTkFont("Segoe UI", 11),
            text_color=CLR_SUBTEXT
        ).pack(anchor="w", padx=14, pady=(0, 10))

        # Duration selector
        dur_frame = ctk.CTkFrame(self, fg_color=CLR_PANEL, corner_radius=12)
        dur_frame.pack(fill="x", padx=16, pady=8)

        ctk.CTkLabel(
            dur_frame, text="⏱  Thời gian khóa (phút):",
            font=ctk.CTkFont("Segoe UI", 13),
            text_color=CLR_TEXT
        ).pack(side="left", padx=14, pady=14)

        self.duration_var = ctk.IntVar(value=25)
        self.spinbox = ctk.CTkEntry(
            dur_frame, textvariable=self.duration_var,
            width=80, height=36,
            font=ctk.CTkFont("Segoe UI", 14, "bold"),
            justify="center"
        )
        self.spinbox.pack(side="left", padx=8)

        less_btn = ctk.CTkButton(dur_frame, text="−", width=36, height=36,
                                  fg_color=CLR_ACCENT, corner_radius=6,
                                  command=lambda: self._adjust(-5))
        less_btn.pack(side="left", padx=2)

        more_btn = ctk.CTkButton(dur_frame, text="+", width=36, height=36,
                                  fg_color=CLR_ACCENT, corner_radius=6,
                                  command=lambda: self._adjust(5))
        more_btn.pack(side="left", padx=2)

        # Toggle button
        btn_frame = ctk.CTkFrame(self, fg_color="transparent")
        btn_frame.pack(pady=16)

        self.toggle_btn = ctk.CTkButton(
            btn_frame,
            text="🔒  BẬT STRICT MODE",
            font=ctk.CTkFont("Segoe UI", 15, "bold"),
            fg_color=CLR_YELLOW, hover_color="#e0b55c",
            text_color="#1a1a2e",
            width=240, height=50,
            corner_radius=12,
            command=self.toggle_strict
        )
        self.toggle_btn.pack()

        # Countdown display
        self.countdown_frame = ctk.CTkFrame(self, fg_color=CLR_PANEL, corner_radius=16)

        self.countdown_label = ctk.CTkLabel(
            self.countdown_frame,
            text="00:00",
            font=ctk.CTkFont("Segoe UI", 72, "bold"),
            text_color=CLR_YELLOW
        )
        self.countdown_label.pack(pady=(20, 4))

        ctk.CTkLabel(
            self.countdown_frame,
            text="còn lại — giữ vững kỷ luật! 💪",
            font=ctk.CTkFont("Segoe UI", 14),
            text_color=CLR_SUBTEXT
        ).pack(pady=(0, 20))

    def _adjust(self, delta: int):
        val = max(1, min(180, self.duration_var.get() + delta))
        self.duration_var.set(val)

    def toggle_strict(self):
        if self.app.strict_active:
            # Đang active → không cho tắt
            messagebox.showwarning(
                "Strict Mode",
                "Strict Mode đang bật! Bạn không thể tắt cho đến khi hết giờ.\n\nHãy tập trung học! 💪"
            )
        else:
            minutes = self.duration_var.get()
            if minutes < 1:
                minutes = 1
            self._remaining_sec = minutes * 60
            self.app.enable_strict_mode(minutes)
            self._start_countdown()

    def _start_countdown(self):
        self.countdown_frame.pack(fill="x", padx=16, pady=8)
        self.toggle_btn.configure(
            text="🔐  ĐANG KHÓA...",
            fg_color="#636e72",
            hover_color="#636e72",
            text_color="white"
        )
        self._tick()

    def _tick(self):
        if self._remaining_sec <= 0:
            self._end_countdown()
            return
        minutes, seconds = divmod(self._remaining_sec, 60)
        self.countdown_label.configure(text=f"{minutes:02d}:{seconds:02d}")
        self._remaining_sec -= 1
        self._countdown_job = self.after(1000, self._tick)

    def _end_countdown(self):
        self.countdown_label.configure(text="00:00")
        self.app.disable_strict_mode()
        self.countdown_frame.pack_forget()
        self.toggle_btn.configure(
            text="🔒  BẬT STRICT MODE",
            fg_color=CLR_YELLOW,
            hover_color="#e0b55c",
            text_color="#1a1a2e"
        )

    def cancel_countdown(self):
        if self._countdown_job is not None:
            self.after_cancel(self._countdown_job)
            self._countdown_job = None
        self.countdown_label.configure(text="00:00")
        self.countdown_frame.pack_forget()
        self.toggle_btn.configure(
            text="🔒  BẬT STRICT MODE",
            fg_color=CLR_YELLOW,
            hover_color="#e0b55c",
            text_color="#1a1a2e"
        )


# ── Main App Window ───────────────────────────────────────────────────────────

class App(ctk.CTk):
    def __init__(self):
        super().__init__()

        self.strict_active = False
        self._monitor: DisciplineMonitor | None = None
        self._monitor_running = False
        self.tray_icon = None
        self._secret_buffer = []

        self._setup_window()
        self._build_ui()
        self._start_monitor()

        self.protocol("WM_DELETE_WINDOW", self._hide_to_tray)
        self.bind("<Unmap>", self._check_minimize)

    def _setup_window(self):
        self.title("StudyDiscipline — Ky Luat Hoc Tap")
        self.geometry("820x640")
        self.minsize(760, 580)
        self.configure(fg_color=CLR_BG)

        # Icon — works both as .py script and as PyInstaller --onefile .exe
        icon_path = _resource_path("app_icon.ico")
        if os.path.exists(icon_path):
            try:
                self.iconbitmap(icon_path)
            except Exception as e:
                print(f"[App] Could not set icon: {e}")

        self.bind("<Key>", self._on_key_press)


    def _build_ui(self):
        # ── Header ──────────────────────────────────────────────────────────
        header = ctk.CTkFrame(self, fg_color=CLR_ACCENT, height=64, corner_radius=0)
        header.pack(fill="x")
        header.pack_propagate(False)

        self.title_label = ctk.CTkLabel(
            header,
            text="📚  StudyDiscipline",
            font=ctk.CTkFont("Segoe UI", 22, "bold"),
            text_color="white"
        )
        self.title_label.pack(side="left", padx=20, pady=10)
        
        # Secret Exit variables removed

        # Monitor toggle button
        self.monitor_btn = ctk.CTkButton(
            header,
            text="⏸  Dừng giám sát",
            font=ctk.CTkFont("Segoe UI", 12, "bold"),
            fg_color="#636e72", hover_color="#4a5568",
            width=150, height=36, corner_radius=8,
            command=self._toggle_monitor
        )
        self.monitor_btn.pack(side="right", padx=14)

        # Startup toggle
        self.startup_var = ctk.BooleanVar(value=get_startup_enabled())
        startup_check = ctk.CTkCheckBox(
            header,
            text="Khởi động cùng Windows",
            variable=self.startup_var,
            font=ctk.CTkFont("Segoe UI", 11),
            text_color=CLR_TEXT,
            command=self._toggle_startup
        )
        startup_check.pack(side="right", padx=14)

        # ── Tab View ────────────────────────────────────────────────────────
        self.tabview = ctk.CTkTabview(
            self,
            fg_color=CLR_PANEL,
            segmented_button_fg_color=CLR_ACCENT,
            segmented_button_selected_color=CLR_GREEN,
            segmented_button_selected_hover_color="#00a381",
            segmented_button_unselected_color=CLR_ACCENT,
            segmented_button_unselected_hover_color="#1a3a6e",
            text_color=CLR_TEXT,
            corner_radius=12
        )
        self.tabview.pack(fill="both", expand=True, padx=16, pady=(12, 4))

        self.tabview.add("✅  Allowlist")
        self.tabview.add("💀  Game Killer")
        self.tabview.add("🔒  Strict Mode")

        self.allowlist_tab = AllowlistTab(
            self.tabview.tab("✅  Allowlist"), app_ref=self
        )
        self.allowlist_tab.pack(fill="both", expand=True)

        self.game_tab = GameKillerTab(
            self.tabview.tab("💀  Game Killer"), app_ref=self
        )
        self.game_tab.pack(fill="both", expand=True)

        self.strict_tab = StrictModeTab(
            self.tabview.tab("🔒  Strict Mode"), app_ref=self
        )
        self.strict_tab.pack(fill="both", expand=True)

        # ── Log Panel ───────────────────────────────────────────────────────
        self.log_panel = LogPanel(self)
        self.log_panel.pack(fill="x", padx=16, pady=(4, 4))

        # ── Status Bar ──────────────────────────────────────────────────────
        self.status_bar = StatusBar(self)
        self.status_bar.pack(fill="x", side="bottom")

    # ── Monitor control ──────────────────────────────────────────────────────

    def _start_monitor(self):
        self._monitor = DisciplineMonitor(
            on_violation=self._on_violation,
            on_status=self._on_status
        )
        self._monitor.start()
        self._monitor_running = True
        self.status_bar.set_monitoring(True)
        self.monitor_btn.configure(text="⏸  Dừng giám sát", fg_color="#636e72")
        self.log("🚀 Bắt đầu giám sát.", )

    def _stop_monitor(self):
        if self._monitor:
            self._monitor.stop()
            self._monitor = None
        self._monitor_running = False
        self.status_bar.set_monitoring(False)
        self.monitor_btn.configure(text="▶  Bắt đầu", fg_color=CLR_GREEN)
        self.log("⏹ Đã dừng giám sát.")

    def _toggle_monitor(self):
        if self.strict_active:
            messagebox.showwarning("Strict Mode", "Không thể dừng giám sát khi Strict Mode đang BẬT! Kỷ luật lên!")
            return
        if self._monitor_running:
            self._stop_monitor()
        else:
            self._start_monitor()

    # ── Callbacks từ Monitor thread (thread-safe dùng after) ─────────────────

    def _on_violation(self, vtype: str, detail: str):
        self.after(0, self._handle_violation, vtype, detail)

    def _handle_violation(self, vtype: str, detail: str):
        if vtype == "browser_blocked":
            msg = f"🚫 Tab bị chặn: {detail}"
            self.log(msg)
            WarningOverlay(self, "TAB NÀY KHÔNG ĐƯỢC PHÉP!\nĐÃ ĐÓNG TAB.", auto_close_seconds=4)

        elif vtype == "game_killed":
            msg = f"💀 Đã kill game: {detail}"
            self.log(msg)
            WarningOverlay(self, f"GAME ĐÃ BỊ KILL!\n{detail}", auto_close_seconds=4)

        elif vtype == "distraction":
            msg = f"⚠️ Mất tập trung: {detail}"
            self.log(msg)
            WarningOverlay(
                self,
                "BẠN ĐANG KHÔNG HỌC!\nQUAY LẠI NGAY! 📖",
                auto_close_seconds=6
            )

    def _on_status(self, title: str, is_safe: bool):
        self.after(0, self.status_bar.set_window_info, title, is_safe)

    # ── Strict Mode ──────────────────────────────────────────────────────────

    def enable_strict_mode(self, minutes: int):
        self.strict_active = True
        if not self._monitor_running:
            self._start_monitor()
        self.allowlist_tab.lock(True)
        self.game_tab.lock(True)
        if hasattr(self, '_monitor') and self._monitor:
            self._monitor.set_strict_mode(True)
        self._start_watchdog()
        self.log(f"🔒 Strict Mode BẬT — {minutes} phút. Kỷ luật là chìa khóa! 💪")

    def disable_strict_mode(self):
        self.strict_active = False
        self.allowlist_tab.lock(False)
        self.game_tab.lock(False)
        if hasattr(self, '_monitor') and self._monitor:
            self._monitor.set_strict_mode(False)
        self._stop_watchdog()
        self.log("🔓 Strict Mode ĐÃ TẮT — Xuất sắc! 🎉")

    # ── Watchdog ─────────────────────────────────────────────────────────────

    def _start_watchdog(self):
        try:
            import subprocess
            pid = os.getpid()
            exe_path = os.path.abspath("main.py")
            if getattr(sys, 'frozen', False):
                exe_path = sys.executable
                
            wd_path = _resource_path("watchdog.py")
            if os.path.exists(wd_path):
                self._watchdog_proc = subprocess.Popen(
                    [sys.executable, wd_path, str(pid), exe_path],
                    creationflags=subprocess.CREATE_NO_WINDOW
                )
        except Exception as e:
            print(f"Lỗi khởi động watchdog: {e}")

    def _stop_watchdog(self):
        if hasattr(self, '_watchdog_proc') and self._watchdog_proc:
            try:
                self._watchdog_proc.kill()
            except Exception:
                pass
            self._watchdog_proc = None

    def can_edit(self) -> bool:
        if self.strict_active:
            messagebox.showwarning(
                "Strict Mode đang bật",
                "Không thể chỉnh sửa khi Strict Mode đang hoạt động!\nHãy tập trung vào việc học. 💪"
            )
            return False
        return True

    # ── Windows Startup ──────────────────────────────────────────────────────

    def _toggle_startup(self):
        enabled = self.startup_var.get()
        set_startup_enabled(enabled)
        _set_windows_startup(enabled)
        verb = "BẬT" if enabled else "TẮT"
        self.log(f"🖥 Khởi động cùng Windows: {verb}")

    # ── Emergency / Secret Exit ──────────────────────────────────────────────
    
    def _on_key_press(self, event):
        char = getattr(event, "char", "")
        if not char:
            return
        self._secret_buffer.append(char.lower())
        if len(self._secret_buffer) > 5:
            self._secret_buffer.pop(0)

        if self._secret_buffer == SECRET_EXIT_CODE:
            self._secret_buffer.clear()
            if self.strict_active:
                self.disable_strict_mode()
                self.strict_tab.cancel_countdown()
                messagebox.showinfo("Thoát ẩn", "Đã dùng mã bí mật để tắt Strict Mode!")
                self.log("🔓 Đã dùng mã bí mật để tắt Strict Mode!")


    # ── Close & System Tray ──────────────────────────────────────────────────

    def _check_minimize(self, event):
        if event.widget == self:
            if self.wm_state() == 'iconic':
                self._hide_to_tray()

    def _hide_to_tray(self):
        self.withdraw()
        if self.tray_icon is None:
            self._create_tray_icon()

    def _create_tray_icon(self):
        icon_path = _resource_path("app_icon.ico")
        try:
            image = Image.open(icon_path)
        except Exception:
            image = Image.new('RGB', (64, 64), color=(255, 0, 0))

        menu = pystray.Menu(
            pystray.MenuItem("Mở Dashboard", self._restore_from_tray, default=True),
            pystray.MenuItem("Thoát", self._quit_from_tray, enabled=lambda item: not self.strict_active)
        )

        self.tray_icon = pystray.Icon("StudyDiscipline", image, "StudyDiscipline", menu)
        threading.Thread(target=self.tray_icon.run, daemon=True).start()

    def _restore_from_tray(self, icon, item):
        self.after(0, self._do_restore)

    def _do_restore(self):
        self.deiconify()
        self.lift()
        self.focus_force()
        self.state("normal")
        if self.tray_icon:
            self.tray_icon.stop()
            self.tray_icon = None

    def _quit_from_tray(self, icon, item):
        self.after(0, self._do_quit)

    def _do_quit(self):
        if self.strict_active:
            # Menu đã disable tính năng Thoát khi strict_active == True, chặn thêm ở đây để an toàn.
            messagebox.showwarning("🔒 Strict Mode", "Đang trong giờ học. Không thể thoát!")
            return
        if messagebox.askyesno("Thoát", "Bạn có chắc muốn thoát StudyDiscipline?"):
            if self.tray_icon:
                self.tray_icon.stop()
            self._stop_monitor()
            self.destroy()
            os._exit(0)

    # ── Log shortcut ─────────────────────────────────────────────────────────

    def log(self, message: str):
        self.log_panel.log(message)


# ── Windows Startup Registry ──────────────────────────────────────────────────

def _set_windows_startup(enable: bool):
    """Thêm/xóa entry trong Windows Registry để tự khởi động."""
    try:
        import winreg
        key_path = r"Software\Microsoft\Windows\CurrentVersion\Run"
        app_name = "StudyDiscipline"
        exe_path = f'"{sys.executable}" "{os.path.abspath("main.py")}"'

        key = winreg.OpenKey(
            winreg.HKEY_CURRENT_USER,
            key_path,
            0,
            winreg.KEY_SET_VALUE
        )
        if enable:
            winreg.SetValueEx(key, app_name, 0, winreg.REG_SZ, exe_path)
        else:
            try:
                winreg.DeleteValue(key, app_name)
            except FileNotFoundError:
                pass
        winreg.CloseKey(key)
    except Exception as e:
        print(f"[Startup] Registry error: {e}")
