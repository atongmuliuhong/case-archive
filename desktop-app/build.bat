@echo off
chcp 65001 >nul
echo ========================================
echo   案件档案归档工具 - 打包脚本
echo ========================================
echo.

:: 检查Python
python --version >nul 2>&1
if errorlevel 1 (
    echo [错误] 未安装Python，请先安装Python 3.8+
    pause
    exit /b 1
)

:: 检查PyInstaller
pip show pyinstaller >nul 2>&1
if errorlevel 1 (
    echo [安装] 正在安装PyInstaller...
    pip install pyinstaller
)

:: 创建图标目录
if not exist "icon" (
    echo [提示] 请将图标文件(icon.ico)放入icon目录
    echo [提示] 可跳过，使用默认图标
)

:: 打包
echo.
echo [打包] 正在生成可执行文件...
pyinstaller --onefile --windowed --icon=icon\app.ico --name="案件档案归档工具" --add-data=".;." app.py

echo.
echo ========================================
echo   打包完成！
echo ========================================
echo.
echo 可执行文件位置:
echo   dist\案件档案归档工具.exe
echo.
pause
