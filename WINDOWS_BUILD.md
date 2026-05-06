# token 监视器 - Windows 打包说明

## 打包环境要求

- Windows 10 或更高版本
- Python 3.10 或更高版本
- 项目已正确配置（包含 requirements.txt）

## 快速开始

### 方法 1：使用批处理脚本（推荐）

在项目根目录下，双击运行 `build_windows.bat` 或在命令行中执行：

```cmd
build_windows.bat
```

### 方法 2：手动打包

1. 创建并激活虚拟环境：
```cmd
python -m venv venv
venv\Scripts\activate
```

2. 安装依赖：
```cmd
pip install --upgrade pip
pip install -r requirements.txt
pip install pyinstaller
```

3. 执行打包：
```cmd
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

## 输出文件

打包完成后，在项目根目录的 `dist` 文件夹中：
- `token监视器` - 完整应用程序目录
- `token监视器\token监视器.exe` - 主程序入口

## 创建安装包（可选）

使用 NSIS（Nullsoft Scriptable Install System）创建 Windows 安装程序。

1. 下载并安装 NSIS：https://nsis.sourceforge.io/

2. 在项目根目录创建 `installer.nsi` 文件（见下方）。

3. 双击运行 `installer.nsi` 或使用 NSIS 编译：

```cmd
"C:\Program Files (x86)\NSIS\makensis.exe" installer.nsi
```

## NSIS 安装脚本示例

将以下内容保存为 `installer.nsi` 文件：

```nsi
; token 监视器 Windows 安装脚本
!define APPNAME "token监视器"
!define COMPANY "AI Tools"
!define VERSION "1.0.0"
!define DESCRIPTION "AI Token 用量监控工具"

!define APPDIR "dist\token监视器"

; 包含现代 UI
!include "MUI2.nsh"

Name "${APPNAME}"
OutFile "token监视器_Setup.exe"
InstallDir "$PROGRAMFILES64\${APPNAME}"
InstallDirRegKey HKLM "Software\${COMPANY}\${APPNAME}" ""
RequestExecutionLevel admin

;--------------------------------

; 界面设置
!define MUI_ABORTWARNING
!define MUI_ICON "${APPDIR}\icon.ico"
!define MUI_UNICON "${APPDIR}\icon.ico"

; 欢迎页面
!insertmacro MUI_PAGE_WELCOME

; 许可证页面（可选）
;!insertmacro MUI_PAGE_LICENSE "LICENSE.txt"

; 安装目录页面
!insertmacro MUI_PAGE_DIRECTORY

; 安装过程页面
!insertmacro MUI_PAGE_INSTFILES

; 完成页面
!insertmacro MUI_PAGE_FINISH

; 卸载页面
!insertmacro MUI_UNPAGE_WELCOME
!insertmacro MUI_UNPAGE_CONFIRM
!insertmacro MUI_UNPAGE_INSTFILES
!insertmacro MUI_UNPAGE_FINISH

!insertmacro MUI_LANGUAGE "SimpChinese"

;--------------------------------

; 安装程序
Section "${APPNAME}" SecMain

    SetOutPath $INSTDIR

    File /r "${APPDIR}\*.*"

    ; 创建快捷方式
    CreateDirectory "$SMPROGRAMS\${APPNAME}"
    CreateShortcut "$SMPROGRAMS\${APPNAME}\${APPNAME}.lnk" "$INSTDIR\token监视器.exe"
    CreateShortCut "$DESKTOP\${APPNAME}.lnk" "$INSTDIR\token监视器.exe"

    ; 创建卸载程序
    WriteUninstaller "$INSTDIR\uninstall.exe"

    ; 写入注册表
    WriteRegStr HKLM "Software\${COMPANY}\${APPNAME}" "" $INSTDIR
    WriteRegDWORD HKLM "Software\Microsoft\Windows\CurrentVersion\Uninstall\${APPNAME}" "DisplayName" "${APPNAME}"
    WriteRegStr HKLM "Software\Microsoft\Windows\CurrentVersion\Uninstall\${APPNAME}" "UninstallString" "$INSTDIR\uninstall.exe"
    WriteRegDWORD HKLM "Software\Microsoft\Windows\CurrentVersion\Uninstall\${APPNAME}" "Publisher" "${COMPANY}"
    WriteRegStr HKLM "Software\Microsoft\Windows\CurrentVersion\Uninstall\${APPNAME}" "DisplayVersion" "${VERSION}"

SectionEnd

; 卸载程序
Section "Uninstall"
    Delete "$INSTDIR\*.*"
    RMDir /r "$INSTDIR"

    Delete "$SMPROGRAMS\${APPNAME}\*.*"
    RMDir "$SMPROGRAMS\${APPNAME}"
    Delete "$DESKTOP\${APPNAME}.lnk"

    DeleteRegKey HKLM "Software\${COMPANY}\${APPNAME}"
    DeleteRegKey HKLM "Software\Microsoft\Windows\CurrentVersion\Uninstall\${APPNAME}"
SectionEnd
```

## 常见问题

### 1. 找不到模块 'ui'

确保 `--add-data` 参数正确设置，将 `src` 目录内容复制到打包根目录。

### 2. PyQt6 相关错误

确保使用 `--collect-all pyqtgraph` 和 `--collect-all numpy` 参数收集所有依赖。

### 3. Windows 防病毒软件误报

将打包后的文件添加到信任列表，或者对打包程序进行数字签名（可选）。

## 注意事项

- 在 macOS 系统上无法直接打包 Windows 应用，需要在 Windows 环境下进行打包
- 打包前确保项目可以在目标 Windows 系统上正常运行
- 不同 Windows 版本的依赖可能有所不同，建议在目标系统上进行打包

## 跨平台开发建议

如果只有 macOS 系统，可以：

1. 使用虚拟机（Parallels Desktop、VirtualBox 等）
2. 使用云桌面服务
3. 使用 GitHub Actions 或类似 CI/CD 服务进行自动化打包

## CI/CD 自动化打包示例（GitHub Actions）

在 `.github/workflows/build.yml` 中：

```yaml
name: Build Token Monitor
on: [push]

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
```