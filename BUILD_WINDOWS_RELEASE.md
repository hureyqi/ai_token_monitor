# Token 监视器 - Windows 发布指南

## 快速开始

### 方法1：使用自动化构建脚本（推荐）

1. 确保已安装 Python 3.10 或更高版本
2. 双击运行 `build_windows_simple.bat`
3. 等待构建完成
4. 在 `dist\token监视器` 文件夹中找到可执行文件

### 方法2：手动构建

```cmd
# 1. 进入项目目录
cd ai_token_monitor

# 2. 安装依赖
pip install -r requirements.txt
pip install pyinstaller

# 3. 清理旧构建
rd /s /q build dist __pycache__ 2>nul

# 4. 执行打包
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

构建完成后，在 `dist\token监视器` 目录中：
- `token监视器.exe` - 主程序入口
- `_internal\` - 依赖库文件夹

## 创建安装包（可选）

### 使用 NSIS 创建安装程序

1. 下载并安装 NSIS：https://nsis.sourceforge.io/

2. 使用项目中的 `installer.nsi` 脚本：
   ```cmd
   "C:\Program Files (x86)\NSIS\makensis.exe" installer.nsi
   ```

3. 生成的 `token监视器_Setup.exe` 即为安装包

## 发布清单

发布前请确认以下文件已准备就绪：

- [ ] `dist\token监视器\token监视器.exe` - 主程序
- [ ] `dist\token监视器\_internal\` - 依赖文件夹
- [ ] `README.md` - 使用说明
- [ ] （可选）`token监视器_Setup.exe` - 安装包

## 注意事项

1. **首次运行**：Windows可能会显示安全警告，点击"更多信息"→"仍要运行"
2. **杀毒软件**：某些杀毒软件可能误报，请将程序添加到信任列表
3. **依赖问题**：确保所有依赖都已正确打包到 `_internal` 文件夹

## 故障排除

### 问题1：缺少模块 'ui'
确保 `--add-data "src;.` 参数正确设置

### 问题2：PyQt6 相关错误
确保使用 `--collect-all pyqtgraph` 和 `--collect-all numpy` 参数

### 问题3：程序无法启动
检查 `_internal` 文件夹是否包含所有必要的依赖库
