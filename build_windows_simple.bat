@echo off
chcp 65001 >nul
echo ========================================
echo Token 监视器 - Windows 构建脚本
echo ========================================
echo.

REM 检查Python
python --version >nul 2>&1
if errorlevel 1 (
    echo [错误] 未找到Python，请安装Python 3.10或更高版本
    pause
    exit /b 1
)

echo [1/4] 检查Python版本...
python --version
echo.

echo [2/4] 安装依赖...
pip install -r requirements.txt --quiet
if errorlevel 1 (
    echo [警告] 部分依赖安装失败，尝试继续...
)

echo [3/4] 安装PyInstaller...
pip install pyinstaller --quiet

echo [4/4] 清理旧构建并打包...
if exist build rd /s /q build
if exist dist rd /s /q dist

pyinstaller --clean --noconfirm ^
    --name "token监视器" ^
    --windowed ^
    --onedir ^
    --add-data "src;." ^
    --collect-all "pyqtgraph" ^
    --collect-all "numpy" ^
    --collect-all "mitmproxy" ^
    src/main.py

if errorlevel 1 (
    echo.
    echo [错误] 构建失败！
    pause
    exit /b 1
)

echo.
echo ========================================
echo 构建成功！
echo ========================================
echo.
echo 输出位置: dist\token监视器\
echo 主程序: dist\token监视器\token监视器.exe
echo.
pause
