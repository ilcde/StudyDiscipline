# -*- mode: python ; coding: utf-8 -*-
#
# StudyDiscipline.spec
# PyInstaller spec file — build: pyinstaller StudyDiscipline.spec
#
# Bundling strategy:
#   - CustomTkinter ships extra asset files (themes, images) that must be
#     collected explicitly; use collect_data_files() for that.
#   - config.json is written at RUNTIME by config_manager next to the .exe,
#     so we do NOT embed it in the bundle (it would be read-only inside _MEIPASS).
#   - pywin32 needs several hidden imports declared explicitly.

from PyInstaller.utils.hooks import collect_data_files, collect_submodules

# ── Data files ────────────────────────────────────────────────────────────────
datas = []
datas += collect_data_files('customtkinter', include_py_files=False)
# Bundle the .ico file so _resource_path() finds it in sys._MEIPASS
datas += [('app_icon.ico', '.')]

# ── Hidden imports pywin32 needs ──────────────────────────────────────────────
hidden_imports = [
    # pywin32
    'win32timezone',
    'win32api',
    'win32con',
    'win32gui',
    'win32process',
    'pywintypes',
    # PIL
    'PIL._tkinter_finder',
    # plyer Windows backend
    'plyer.platforms.win.notification',
    # customtkinter internals
    'customtkinter',
    # psutil
    'psutil._pswindows',
    'psutil._psutil_windows',
]

block_cipher = None

a = Analysis(
    ['main.py'],
    pathex=['.'],
    binaries=[],
    datas=datas,
    hiddenimports=hidden_imports,
    hookspath=[],
    hooksconfig={},
    runtime_hooks=[],
    excludes=['matplotlib', 'numpy', 'pandas', 'scipy', 'PyQt5', 'PyQt6'],
    win_no_prefer_redirects=False,
    win_private_assemblies=False,
    cipher=block_cipher,
    noarchive=False,
)

pyz = PYZ(a.pure, a.zipped_data, cipher=block_cipher)

exe = EXE(
    pyz,
    a.scripts,
    a.binaries,
    a.zipfiles,
    a.datas,
    [],
    name='StudyDiscipline',
    debug=False,
    bootloader_ignore_signals=False,
    strip=False,
    upx=True,              # Nén UPX nếu có — giảm kích thước .exe
    upx_exclude=[],
    runtime_tmpdir=None,
    console=False,         # Hide console window - GUI only
    disable_windowed_traceback=False,
    argv_emulation=False,
    target_arch=None,
    codesign_identity=None,
    entitlements_file=None,
    icon='app_icon.ico',   # EXE taskbar + window icon
)
