@echo off
chcp 65001 >nul
echo ========================================
echo Token 监视器 - Windows 构建脚本
echo ========================================
echo.

REM 查找Python
set PYTHON_CMD=
for %%p in (python python3 py) do (
    %%p --version >nul 2>&1
    if not errorlevel 1 (
        set PYTHON_CMD=%%p
        goto :python_found
    )
)

:python_not_found
echo [错误] 未找到Python！
echo.
echo 请安装Python 3.10或更高版本，并确保添加到PATH环境变量中
echo 下载地址：https://www.python.org/downloads/
echo.
pause
exit /b 1

:python_found
echo [1/5] 使用Python: %PYTHON_CMD%
%PYTHON_CMD% --version
echo.

echo [2/5] 检查pip...
%PYTHON_CMD% -m pip --version >nul 2>&1
if errorlevel 1 (
    echo [错误] pip未找到！
    pause
    exit /b 1
)

echo [3/5] 安装依赖...
%PYTHON_CMD% -m pip install -r requirements.txt
if errorlevel 1 (
    echo [警告] 部分依赖安装失败，尝试继续...
)

echo [4/5] 安装PyInstaller...
%PYTHON_CMD% -m pip install pyinstaller

echo [5/5] 清理旧构建并打包...
if exist build rd /s /q build
if exist dist rd /s /q dist

%PYTHON_CMD% -m PyInstaller --clean --noconfirm token监视器_win.spec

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
echo 下一步：
echo 1. 测试运行 token监视器.exe
echo 2. （可选）使用 NSIS 创建安装包
echo 3. 打包 dist\token监视器 文件夹发布
echo.
pause
