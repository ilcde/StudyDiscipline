"""
config_manager.py — Đọc/ghi cấu hình ứng dụng vào config.json
"""

import json
import os
import sys


def _get_app_dir() -> str:
    """
    Trả về thư mục AppData/Roaming/StudyDiscipline để lưu config.
    """
    appdata = os.getenv('APPDATA')
    if not appdata:
        appdata = os.path.expanduser("~")
    dir_path = os.path.join(appdata, "StudyDiscipline")
    if not os.path.exists(dir_path):
        os.makedirs(dir_path)
    return dir_path

CONFIG_PATH = os.path.join(_get_app_dir(), "config.json")

DEFAULT_CONFIG = {
    "allowlist_urls": [],
    "game_processes": [
        "league of legends.exe",
        "valorant.exe",
        "steam.exe",
        "epicgameslauncher.exe",
        "riotclientservices.exe"
    ],
    "check_interval_seconds": 5,
    "distraction_timeout_seconds": 60,
    "startup_enabled": False
}


def load_config() -> dict:
    """Đọc config.json, trả về dict. Nếu file không tồn tại thì tạo mới."""
    if not os.path.exists(CONFIG_PATH):
        save_config(DEFAULT_CONFIG)
        return dict(DEFAULT_CONFIG)

    try:
        with open(CONFIG_PATH, "r", encoding="utf-8") as f:
            data = json.load(f)
        # Merge missing keys từ DEFAULT_CONFIG
        for key, val in DEFAULT_CONFIG.items():
            if key not in data:
                data[key] = val
        return data
    except (json.JSONDecodeError, IOError) as e:
        print(f"[ConfigManager] Lỗi đọc config: {e} → Dùng config mặc định")
        save_config(DEFAULT_CONFIG)
        return dict(DEFAULT_CONFIG)


def save_config(data: dict) -> bool:
    """Ghi dict ra config.json."""
    try:
        with open(CONFIG_PATH, "w", encoding="utf-8") as f:
            json.dump(data, f, ensure_ascii=False, indent=2)
        return True
    except IOError as e:
        print(f"[ConfigManager] Lỗi ghi config: {e}")
        return False


def get_allowlist() -> list:
    return load_config().get("allowlist_urls", [])


def set_allowlist(urls: list):
    cfg = load_config()
    cfg["allowlist_urls"] = urls
    save_config(cfg)


def get_game_processes() -> list:
    return load_config().get("game_processes", [])


def set_game_processes(processes: list):
    cfg = load_config()
    cfg["game_processes"] = processes
    save_config(cfg)


def get_interval() -> int:
    return load_config().get("check_interval_seconds", 5)


def get_distraction_timeout() -> int:
    return load_config().get("distraction_timeout_seconds", 60)


def get_startup_enabled() -> bool:
    return load_config().get("startup_enabled", False)


def set_startup_enabled(enabled: bool):
    cfg = load_config()
    cfg["startup_enabled"] = enabled
    save_config(cfg)
