# token 监视器 - 完整打包指南

## 项目结构

```
ai_token_monitor/
├── src/                    # 源代码目录
│   ├── main.py           # 主程序入口
│   ├── core/             # 核心模块
│   └── ui/               # UI 模块
├── venv/                  # 虚拟环境（可选）
├── requirements.txt       # Python 依赖
├── build_mac.sh          # macOS 打包脚本
├── build_windows.bat      # Windows 打包脚本
├── installer.nsi         # NSIS 安装脚本
├── WINDOWS_BUILD.md     # Windows 打包说明
├── ICONS_README.md      # 图标说明
└── README.md            # 项目说明
```

## macOS 打包

### 快速开始

```bash
# 1. 激活虚拟环境
source venv/bin/activate

# 2. 运行打包脚本
chmod +x build_mac.sh
./build_mac.sh
```

### 手动打包

```bash
source venv/bin/activate

pyinstaller --clean --noconfirm \
    --name "token监视器" \
    --windowed \
    --onedir \
    --osx-bundle-identifier "com.tokenmonitor.app" \
    --add-data "src:." \
    --collect-all "pyqtgraph" \
    --collect-all "numpy" \
    --collect-all "mitmproxy" \
    src/main.py

# 可选：创建 DMG（需要安装 create-dmg）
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
```

## Windows 打包

### 注意事项

⚠️ **重要提示**：在 macOS 系统上无法直接打包 Windows 应用，需要使用以下方法：
1. Windows 物理机/虚拟机
2. GitHub Actions（云打包）
3. 其他 CI/CD 服务

### 方法 1：本地打包（Windows 环境）

1. 确保项目完整下载到 Windows 系统
2. 双击运行 `build_windows.bat`，或在命令行中：

```cmd
# 激活虚拟环境
venv\Scripts\activate.bat

# 执行打包
pyinstaller --clean --noconfirm ^
    --name "token监视器" ^
    --windowed ^
    --onedir ^
    --add-data "src;." ^
    --collect-all "pyqtgraph" ^
    --collect-all "numpy" ^
    --collect-all "mitmproxy" ^
    src/main.py
```

### 方法 2：使用 GitHub Actions 自动打包

在项目根目录创建 `.github/workflows/build.yml`：

```yaml
name: Build Token Monitor

on:
  push:
    branches: [ main ]
  pull_request:
    branches: [ main ]
  release:
    types: [ created ]

jobs:
  build-windows:
    runs-on: windows-latest
    steps:
    - uses: actions/checkout@v4
    - name: Set up Python
      uses: actions/setup-python@v5
      with:
        python-version: '3.11'
    - name: Install dependencies
      run: |
        python -m pip install --upgrade pip
        pip install -r requirements.txt
        pip install pyinstaller
    - name: Build application
      run: |
        pyinstaller --clean --noconfirm `
          --name "token监视器" `
          --windowed `
          --onedir `
          --add-data "src;." `
          --collect-all "pyqtgraph" `
          --collect-all "numpy" `
          --collect-all "mitmproxy" `
          src/main.py
    - name: Upload artifacts
      uses: actions/upload-artifact@v4
      with:
        name: token-monitor-windows
        path: dist/token监视器

  build-macos:
    runs-on: macos-latest
    steps:
    - uses: actions/checkout@v4
    - name: Set up Python
      uses: actions/setup-python@v5
      with:
        python-version: '3.11'
    - name: Install dependencies
      run: |
        python -m pip install --upgrade pip
        pip install -r requirements.txt
        pip install pyinstaller
    - name: Build application
      run: |
        pyinstaller --clean --noconfirm \
          --name "token监视器" \
          --windowed \
          --onedir \
          --osx-bundle-identifier "com.tokenmonitor.app" \
          --add-data "src:." \
          --collect-all "pyqtgraph" \
          --collect-all "numpy" \
          --collect-all "mitmproxy" \
          src/main.py
    - name: Upload artifacts
      uses: actions/upload-artifact@v4
      with:
        name: token-monitor-macos
        path: dist/token监视器.app
```

## 跨平台打包配置文件

为确保两个平台使用相同配置，建议使用以下方式：

### 方法 1：分别创建 spec 文件

#### macOS 配置 (`token监视器_mac.spec`)
```python
# -*- mode: python ; coding: utf-8 -*-

a = Analysis(
    ['src/main.py'],
    pathex=[],
    binaries=[],
    datas=[('src', '.')],
    hiddenimports=[],
    hookspath=[],
    hooksconfig={},
    runtime_hooks=[],
    excludes=[],
    noarchive=False,
    optimize=0,
)

pyz = PYZ(a.pure)

exe = EXE(
    pyz,
    a.scripts,
    a.binaries,
    a.datas,
    [],
    name='token监视器',
    debug=False,
    bootloader_ignore_signals=False,
    strip=False,
    upx=True,
    upx_exclude=[],
    runtime_tmpdir=None,
    console=False,
    disable_windowed_traceback=False,
    argv_emulation=False,
    target_arch=None,
    codesign_identity=None,
    entitlements_file=None,
)

app = BUNDLE(
    exe,
    name='token监视器.app',
    icon=None,
    bundle_identifier='com.tokenmonitor.app',
)
```

#### Windows 配置 (`token监视器_win.spec`)
```python
# -*- mode: python ; coding: utf-8 -*-

a = Analysis(
    ['src/main.py'],
    pathex=[],
    binaries=[],
    datas=[('src', '.')],
    hiddenimports=[],
    hookspath=[],
    hooksconfig={},
    runtime_hooks=[],
    excludes=[],
    noarchive=False,
    optimize=0,
)

pyz = PYZ(a.pure)

exe = EXE(
    pyz,
    a.scripts,
    a.binaries,
    a.datas,
    [],
    name='token监视器',
    debug=False,
    bootloader_ignore_signals=False,
    strip=False,
    upx=True,
    upx_exclude=[],
    runtime_tmpdir=None,
    console=False,
    disable_windowed_traceback=False,
    argv_emulation=False,
    target_arch=None,
    codesign_identity=None,
    entitlements_file=None,
)
```

## 打包输出说明

### macOS
- `dist/token监视器.app` - macOS 应用程序包
- `dist/token监视器.dmg` - 磁盘镜像安装包（如已创建）

### Windows
- `dist/token监视器/` - 完整应用程序目录
- `dist/token监视器/token监视器.exe` - 可执行文件
- `token监视器_Setup.exe` - NSIS 安装程序（如已创建）

## 常见问题

### 跨平台打包遇到的问题

#### 1. 路径分隔符
- macOS 使用 `/`
- Windows 使用 `\`
- 在代码中使用 `os.path.sep` 或 `pathlib`

#### 2. 文件编码
- 在代码中确保使用 `utf-8` 编码读写文件

#### 3. 系统特定功能
- 使用 `sys.platform` 或 `platform.system()` 判断操作系统

### 打包文件太大？

可以考虑：
1. 使用 UPX 压缩（PyInstaller 已内置）
2. 排除不需要的模块
3. 使用精简依赖

### 安全提示

#### macOS
- 如果应用无法打开，在「系统设置 → 隐私与安全性」中允许打开
- 可以对应用进行代码签名（可选）

#### Windows
- 可能会被防病毒软件误报，添加到信任列表
- 可以对可执行文件进行数字签名（可选）

## 版本发布建议

1. 同时提供 macOS 和 Windows 版本
2. 提供完整安装包（DMG/EXE）和精简包
3. 在 release 页面附上更新日志
4. 提供截图和演示视频

## 文档资源

- [WINDOWS_BUILD.md](WINDOWS_BUILD.md) - Windows 详细打包指南
- [ICONS_README.md](ICONS_README.md) - 图标资源说明
- [README.md](README.md) - 项目功能说明

---

**提示**：详细的 Windows 打包步骤请查看 [WINDOWS_BUILD.md](WINDOWS_BUILD.md) 文件。