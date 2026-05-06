#!/bin/bash
# token 监视器 - macOS 打包脚本

set -e

# 项目根目录
PROJECT_DIR="$( cd "$( dirname "${BASH_SOURCE[0]}" )" && pwd )"
cd "$PROJECT_DIR"

# 创建虚拟环境（如果不存在）
if [ ! -d "venv" ]; then
    echo "创建虚拟环境..."
    python3 -m venv venv
fi

# 激活虚拟环境
source venv/bin/activate

# 安装依赖
echo "安装依赖..."
pip install --upgrade pip
pip install -r requirements.txt
pip install pyinstaller

# 清理旧的构建
echo "清理旧的构建..."
rm -rf build dist __pycache__

# 打包应用 (使用 onedir 模式，包含所有必要模块)
echo "打包应用..."
pyinstaller --clean --noconfirm \
    --name "token监视器" \
    --windowed \
    --onedir \
    --osx-bundle-identifier "com.tokenmonitor.app" \
    --add-data "src:." \
    --hidden-import "uuid" \
    --hidden-import "json" \
    --hidden-import "csv" \
    --hidden-import "datetime" \
    --hidden-import "time" \
    --hidden-import "os" \
    --hidden-import "sys" \
    --hidden-import "threading" \
    --hidden-import "pyqtgraph" \
    --hidden-import "numpy" \
    --hidden-import "mitmproxy" \
    src/main.py

# 创建 DMG
echo "创建 DMG..."
if command -v create-dmg &> /dev/null; then
    create-dmg \
        --volname "token监视器" \
        --window-pos 200 120 \
        --window-size 800 400 \
        --icon-size 100 \
        --icon "token监视器.app" 200 190 \
        --hide-extension "token监视器.app" \
        --app-drop-link 600 185 \
        "dist/token监视器.dmg" \
        "dist/token监视器.app"
else
    echo "警告: create-dmg 未安装，跳过 DMG 创建"
    echo "请运行: brew install create-dmg"
fi

echo "打包完成！"
echo "应用位置: dist/token监视器.app"