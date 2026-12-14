@echo off
chcp 65001 >nul
echo ============================================================
echo   CAP NHAT KHO PHAP LY OBSIDIAN TU GITHUB (1-CLICK)
echo ============================================================
cd /d "%~dp0..\.."
git pull --ff-only
if %errorlevel% neq 0 (
    echo [CANH BAO] Khong the fast-forward. Vui long kiem tra git status.
    pause
    exit /b 1
)
python "%~dp0setup_vault.py" --in-place --skip-test
echo.
echo [HOAN TAT] Kho Phap ly va chi muc tim kiem da duoc cap nhat moi nhat!
pause
