"""
main.py — Entry point cho Study Discipline Monitor
  - Singleton guard (chỉ chạy 1 instance)
  - Tự đăng ký Windows startup nếu được bật
  - Khởi động App từ app.py
"""

import sys
import os
import ctypes

# ── Singleton: dùng mutex Windows để chỉ cho phép 1 instance ───────────────
MUTEX_NAME = "StudyDiscipline_SingletonMutex_v1"
_mutex = None


def _acquire_singleton():
    global _mutex
    _mutex = ctypes.windll.kernel32.CreateMutexW(None, True, MUTEX_NAME)
    last_err = ctypes.windll.kernel32.GetLastError()
    if last_err == 183:  # ERROR_ALREADY_EXISTS
        ctypes.windll.user32.MessageBoxW(
            0,
            "StudyDiscipline đã đang chạy!\nKiểm tra trong system tray hoặc taskbar.",
            "Study Discipline",
            0x40  # MB_ICONINFORMATION
        )
        sys.exit(0)


def _check_admin():
    """Cảnh báo nếu không chạy với quyền Admin (Game Killer cần admin để kill protected process)."""
    try:
        is_admin = ctypes.windll.shell32.IsUserAnAdmin()
        if not is_admin:
            print("[Main] Cảnh báo: Không chạy với quyền Admin. "
                  "Một số game có anti-cheat có thể không bị kill được.")
    except Exception:
        pass


def main():
    # Đảm bảo chạy từ đúng thư mục chứa file này
    os.chdir(os.path.dirname(os.path.abspath(__file__)))

    _acquire_singleton()
    _check_admin()

    # Import và chạy UI
    from app import App
    app = App()
    app.mainloop()


if __name__ == "__main__":
    main()
