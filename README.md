<div align="center">

<img src="app_icon.svg" alt="StudyDiscipline Logo" width="100"/>

# 📚 StudyDiscipline

**Ứng dụng kỷ luật học tập thông minh dành cho Windows**

[![Python](https://img.shields.io/badge/Python-3.10%2B-3776AB?style=flat-square&logo=python&logoColor=white)](https://www.python.org/)
[![Platform](https://img.shields.io/badge/Platform-Windows%2010%2F11-0078D6?style=flat-square&logo=windows&logoColor=white)](https://www.microsoft.com/windows)
[![License](https://img.shields.io/badge/License-MIT-green?style=flat-square)](LICENSE)
[![Release](https://img.shields.io/github/v/release/ilcde/StudyDiscipline?style=flat-square&color=orange)](https://github.com/ilcde/StudyDiscipline/releases/latest)

> 🎯 **Tự động chặn web giải trí, kill game và giám sát tập trung — để bạn học không xao nhãng.**

</div>

---

## ✨ Tính năng nổi bật

| Tính năng | Mô tả |
|-----------|-------|
| 🌐 **URL Allowlist** | Chỉ cho phép các domain học tập (GitHub, Wikipedia, Coursera, v.v.). Tab không hợp lệ bị đóng ngay bằng `Ctrl+W` |
| 💀 **Game Killer** | Tự động phát hiện và kill process game (League, Valorant, Steam, ...) |
| 🔒 **Strict Mode** | Khóa toàn bộ app trong X phút — không thể tắt cho đến khi hết giờ |
| 👁️ **Giám sát thời gian thực** | Theo dõi cửa sổ đang focus, hiển thị trạng thái trong thanh dưới |
| ⚠️ **Overlay cảnh báo** | Màn hình đỏ fullscreen + tiếng beep khi mất tập trung |
| 🐕 **Watchdog** | Tự khởi động lại app nếu bị đóng đột ngột khi đang trong Strict Mode |
| 🔔 **System Tray** | Thu nhỏ xuống khay hệ thống, chạy nền liên tục |
| 🖥️ **Khởi động cùng Windows** | Tự động chạy khi bật máy |

---

## 📸 Giao diện

> *Dark mode cao cấp với thiết kế tối giản, chuyên nghiệp*

```
┌─────────────────────────────────────────────────────────────┐
│  📚 StudyDiscipline        [Khởi động cùng Windows] [⏸ Dừng] │
├─────────────────────────────────────────────────────────────┤
│  ✅ Allowlist  │  💀 Game Killer  │  🔒 Strict Mode          │
│                                                               │
│  [  Nhập domain...                          ] [ + Thêm ]     │
│                                                               │
│  🔑 github.com                                               │
│  🔑 stackoverflow.com                                        │
│  🔑 coursera.org                                             │
├─────────────────────────────────────────────────────────────┤
│  📋 Nhật Ký Hoạt Động                                         │
│  [10:30:01]  🚀 Bắt đầu giám sát.                            │
│  [10:32:15]  🚫 Tab bị chặn: youtube.com/watch?v=...         │
├─────────────────────────────────────────────────────────────┤
│  ●  Đang giám sát                    🖥 github.com — Safe ✅  │
└─────────────────────────────────────────────────────────────┘
```

---

## 🚀 Cài đặt nhanh (Dành cho người dùng)

### Cách 1: Tải file `.exe` (Khuyến nghị — không cần cài Python)

1. Vào trang **[Releases](https://github.com/ilcde/StudyDiscipline/releases/latest)**
2. Tải file `StudyDiscipline.exe`
3. Double-click để chạy — **không cần cài đặt gì thêm!**

> ⚠️ Windows có thể hiện cảnh báo SmartScreen (vì app chưa có chữ ký số). Chọn **"More info" → "Run anyway"** để tiếp tục.

---

## 🛠️ Cài đặt từ Source Code (Dành cho developer)

### Yêu cầu hệ thống

- **OS:** Windows 10 / 11 (64-bit)
- **Python:** 3.10 trở lên
- **Quyền Admin** *(tuỳ chọn, cần để kill protected processes)*

### Bước 1 — Clone repository

```bash
git clone https://github.com/ilcde/StudyDiscipline.git
cd StudyDiscipline
```

### Bước 2 — Tạo virtual environment *(khuyến nghị)*

```bash
python -m venv venv
venv\Scripts\activate
```

### Bước 3 — Cài đặt dependencies

```bash
pip install -r requirements.txt
```

<details>
<summary>📦 Danh sách thư viện đầy đủ</summary>

| Thư viện | Phiên bản | Mô tả |
|----------|-----------|-------|
| `customtkinter` | ≥5.2.2 | Giao diện hiện đại |
| `psutil` | ≥5.9.0 | Quản lý process |
| `pywin32` | ≥306 | Windows API (GUI detection) |
| `pyautogui` | ≥0.9.54 | Gửi phím tắt (Ctrl+W) |
| `uiautomation` | ≥2.0.29 | Đọc URL từ thanh địa chỉ trình duyệt |
| `pystray` | ≥0.19.5 | System tray icon |
| `Pillow` | ≥10.0.0 | Xử lý ảnh icon |
| `plyer` | ≥2.1.0 | Thông báo hệ thống |

</details>

### Bước 4 — Chạy ứng dụng

```bash
python main.py
```

> 💡 Chạy với quyền Admin để Game Killer hoạt động đầy đủ:
> ```bash
> # Mở PowerShell với quyền Admin, rồi chạy:
> python main.py
> ```

---

## ⚙️ Cấu hình

Sau lần chạy đầu tiên, file cấu hình được tạo tự động tại:

```
%APPDATA%\StudyDiscipline\config.json
```

Bạn có thể chỉnh sửa trực tiếp trong giao diện app hoặc sửa file JSON:

```jsonc
{
  "allowlist_urls": [
    "github.com",
    "stackoverflow.com",
    "coursera.org"
  ],
  "game_processes": [
    "league of legends.exe",
    "valorant.exe",
    "steam.exe"
  ],
  "check_interval_seconds": 5,        // Chu kỳ kiểm tra (giây)
  "distraction_timeout_seconds": 60,  // Thời gian mất tập trung tối đa
  "startup_enabled": false            // Khởi động cùng Windows
}
```

---

## 🔒 Strict Mode — Hướng dẫn sử dụng

1. Vào tab **🔒 Strict Mode**
2. Chọn thời gian (mặc định 25 phút — Pomodoro)
3. Nhấn **"BẬT STRICT MODE"**
4. Trong lúc Strict Mode bật:
   - Nút đóng app bị vô hiệu hóa
   - Không thể chỉnh sửa danh sách
   - Task Manager bị kill tự động
   - Watchdog tự khởi động lại nếu bạn cố tắt app

> 🔑 **Mã thoát khẩn cấp:** Nếu cần tắt khẩn cấp, gõ mã bí mật của bạn vào cửa sổ app (mã mặc định là `admin` — **hãy đổi ngay** trong file `app.py` ở biến `SECRET_EXIT_CODE`).

---

## 🔨 Build file .exe từ source

```bash
# Cài PyInstaller nếu chưa có
pip install pyinstaller

# Build (hoặc double-click build.bat)
pyinstaller StudyDiscipline.spec --clean --noconfirm
```

File output: `dist\StudyDiscipline.exe`

---

## 🗂️ Cấu trúc project

```
StudyDiscipline/
├── main.py              # Entry point — singleton guard, khởi động app
├── app.py               # Giao diện chính (CustomTkinter)
├── monitor.py           # Background thread giám sát window & process
├── overlay.py           # Cửa sổ cảnh báo fullscreen
├── config_manager.py    # Đọc/ghi config.json
├── watchdog.py          # Tự restart app nếu bị kill trong Strict Mode
├── requirements.txt     # Dependencies
├── StudyDiscipline.spec # PyInstaller build config
├── build.bat            # Script build một click
├── app_icon.ico         # Icon ứng dụng
└── app_icon.svg         # Icon nguồn (vector)
```

---

## 🤝 Đóng góp

Mọi Pull Request và Issue đều được chào đón! Vui lòng:
1. Fork repository
2. Tạo branch mới (`git checkout -b feature/ten-tinh-nang`)
3. Commit thay đổi (`git commit -m 'feat: thêm tính năng X'`)
4. Push lên branch (`git push origin feature/ten-tinh-nang`)
5. Mở Pull Request

---

## 📄 License

Phân phối theo giấy phép **MIT License** — xem file [LICENSE](LICENSE) để biết thêm chi tiết.

---

<div align="center">

Made with ❤️ by **ilcde** — *Kỷ luật là chìa khóa thành công* 💪

</div>
