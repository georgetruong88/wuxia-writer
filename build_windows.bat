@echo off
:: ══════════════════════════════════════════════════════════════
:: Build KiemButGiangHo.exe cho Windows 11
:: Chạy file này trên máy Windows để tạo file .exe
:: ══════════════════════════════════════════════════════════════
chcp 65001 >nul
echo.
echo  ⚔  KIẾM BÚT GIANG HỒ — Windows Build Script
echo  ══════════════════════════════════════════════
echo.

:: Kiểm tra Python
python --version >nul 2>&1
if errorlevel 1 (
    echo  ✗ Không tìm thấy Python! Tải tại: https://python.org
    pause & exit /b 1
)
echo  ✓ Python OK

:: Cài PyInstaller + Rich
echo  → Cài dependencies...
pip install pyinstaller rich --quiet
if errorlevel 1 (
    echo  ✗ Lỗi cài pip! Thử: pip install pyinstaller rich
    pause & exit /b 1
)
echo  ✓ Dependencies OK

:: Build .exe
echo  → Đang build KiemButGiangHo.exe...
pyinstaller KiemButGiangHo.spec ^
  --distpath dist ^
  --workpath build ^
  --noconfirm --clean

if errorlevel 1 (
    echo  ✗ Build thất bại!
    pause & exit /b 1
)

echo.
echo  ════════════════════════════════════════════
echo   ✓ BUILD THÀNH CÔNG!
echo   File: dist\KiemButGiangHo.exe
echo   Chạy: dist\KiemButGiangHo.exe
echo  ════════════════════════════════════════════
echo.
pause
