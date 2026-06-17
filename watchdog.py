"""
watchdog.py — Giám sát app chính, khởi động lại nếu bị tắt đột ngột khi học
"""
import sys
import os
import time
import psutil
import subprocess

def run_watchdog(target_pid, exe_path):
    print(f"[Watchdog] Đang giám sát PID {target_pid}. App path: {exe_path}")
    while True:
        try:
            time.sleep(2)
            if not psutil.pid_exists(target_pid):
                print("[Watchdog] App chính đã chết! Khởi động lại...")
                # Start app again
                if exe_path.endswith('.py'):
                    # Môi trường dev (python script)
                    # Use same python executable that launched watchdog (or default to python)
                    subprocess.Popen([sys.executable, exe_path], creationflags=subprocess.CREATE_NO_WINDOW)
                else:
                    # Môi trường bundle (exe)
                    subprocess.Popen([exe_path], creationflags=subprocess.CREATE_NO_WINDOW)
                break
        except Exception as e:
            print(f"[Watchdog] Lỗi: {e}")
            break

if __name__ == "__main__":
    if len(sys.argv) < 3:
        sys.exit(1)
    run_watchdog(int(sys.argv[1]), sys.argv[2])
