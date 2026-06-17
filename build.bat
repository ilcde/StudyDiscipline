@echo off
:: ============================================================
::  StudyDiscipline — Build Script
::  Tạo file .exe một cú click: double-click file này là xong.
:: ============================================================
title StudyDiscipline Builder
color 0B

echo.
echo  =====================================================
echo    StudyDiscipline -- PyInstaller Build Script
echo  =====================================================
echo.

:: Đến đúng thư mục
cd /d "%~dp0"

:: Kiểm tra PyInstaller
where pyinstaller >nul 2>&1
if errorlevel 1 (
    echo [!] PyInstaller chua duoc cai. Dang cai dat...
    pip install pyinstaller
)

:: Dọn build cũ
echo [1/3] Xoa build cu...
if exist "build"  rmdir /s /q "build"
if exist "dist"   rmdir /s /q "dist"
if exist "__pycache__" rmdir /s /q "__pycache__"

:: Build
echo [2/3] Dang build .exe (co the mat 1-3 phut)...
pyinstaller StudyDiscipline.spec --clean --noconfirm

:: Kiểm tra output
echo [3/3] Kiem tra ket qua...
if exist "dist\StudyDiscipline.exe" (
    echo.
    echo  ============================================
    echo    BUILD THANH CONG!
    echo    File: dist\StudyDiscipline.exe
    echo  ============================================
    echo.
    for %%F in ("dist\StudyDiscipline.exe") do (
        echo    Kich thuoc: %%~zF bytes
    )
    echo.
    echo  Nhan phim bat ky de mo thu thu muc dist\...
    pause >nul
    explorer "dist"
) else (
    echo.
    echo  [LOI] Build that bai. Kiem tra log phia tren.
    echo.
    pause
)
