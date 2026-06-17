"""
overlay.py — Cửa sổ cảnh báo fullscreen khi mất tập trung
"""

import tkinter as tk
import threading
import winsound
import time


class WarningOverlay:
    """
    Hiển thị một cửa sổ fullscreen đỏ với âm thanh beep.
    Tự động đóng sau `auto_close_seconds` giây hoặc khi user click vào nó.
    """

    _lock = threading.Lock()
    _active = False

    def __init__(self, parent_root: tk.Misc, message: str = "BẠN ĐANG KHÔNG HỌC!\nQUAY LẠI NGAY!", auto_close_seconds: int = 6):
        with WarningOverlay._lock:
            if WarningOverlay._active:
                return  # Không tạo nhiều overlay cùng lúc
            WarningOverlay._active = True

        self.auto_close = auto_close_seconds
        self._build(parent_root, message)

    def _build(self, parent, message):
        self.win = tk.Toplevel(parent)
        self.win.attributes("-fullscreen", True)
        self.win.attributes("-topmost", True)
        self.win.configure(bg="#C0392B")
        self.win.protocol("WM_DELETE_WINDOW", self._dismiss)

        # Bắt Escape để dismiss
        self.win.bind("<Escape>", lambda e: self._dismiss())
        self.win.bind("<Button-1>", lambda e: self._dismiss())

        # Icon cảnh báo
        icon_label = tk.Label(
            self.win,
            text="⚠",
            font=("Segoe UI", 100),
            fg="#FFD700",
            bg="#C0392B"
        )
        icon_label.pack(pady=(80, 10))

        # Nội dung chính
        msg_label = tk.Label(
            self.win,
            text=message,
            font=("Segoe UI", 48, "bold"),
            fg="white",
            bg="#C0392B",
            justify="center",
            wraplength=1200
        )
        msg_label.pack(pady=10)

        # Hướng dẫn bấm để đóng
        hint_label = tk.Label(
            self.win,
            text="Click hoặc nhấn ESC để đóng",
            font=("Segoe UI", 20),
            fg="#FADBD8",
            bg="#C0392B"
        )
        hint_label.pack(pady=(20, 0))

        # Countdown
        self.countdown_var = tk.StringVar(value=f"Tự động đóng sau {self.auto_close}s")
        countdown_label = tk.Label(
            self.win,
            textvariable=self.countdown_var,
            font=("Segoe UI", 16),
            fg="#FADBD8",
            bg="#C0392B"
        )
        countdown_label.pack(pady=5)

        # Âm thanh (trong thread riêng để không block UI)
        threading.Thread(target=self._play_beep, daemon=True).start()

        # Bắt đầu countdown
        self._countdown(self.auto_close)

        self.win.focus_force()
        self.win.grab_set()

    def _play_beep(self):
        for _ in range(3):
            try:
                winsound.Beep(880, 400)
                time.sleep(0.15)
                winsound.Beep(660, 300)
                time.sleep(0.1)
            except Exception:
                pass

    def _countdown(self, remaining: int):
        if remaining <= 0:
            self._dismiss()
            return
        self.countdown_var.set(f"Tự động đóng sau {remaining}s")
        self.win.after(1000, self._countdown, remaining - 1)

    def _dismiss(self):
        try:
            self.win.grab_release()
            self.win.destroy()
        except Exception:
            pass
        finally:
            with WarningOverlay._lock:
                WarningOverlay._active = False
