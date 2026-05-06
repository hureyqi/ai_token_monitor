# 图标资源说明

## 推荐的图标格式

为了获得最佳兼容性，建议使用以下格式：
- `.ico` - Windows 图标（支持多分辨率）
- `.icns` - macOS 图标

## 如何创建 ICO 文件

### 方法 1：使用在线转换工具
1. 访问 https://convertio.co/zh/png-ico/
2. 上传您的图片文件
3. 选择 ICO 格式并下载

### 方法 2：使用 ImageMagick
```bash
# 安装 ImageMagick（macOS）
brew install imagemagick

# 转换为 ICO
convert icon.png -define icon:auto-resize=256,128,64,48,32,16 icon.ico
```

### 方法 3：使用 GIMP
1. 在 GIMP 中打开您的图标
2. 导出为 .ico 格式，选择合适的分辨率

## 图标放置位置

在项目根目录创建 `assets` 文件夹，然后：
- macOS: 将 `icon.icns` 放入 `assets/`
- Windows: 将 `icon.ico` 放入 `assets/`

## 在 PyInstaller 中使用图标

### macOS
```bash
pyinstaller --icon "assets/icon.icns" ...
```

### Windows
```cmd
pyinstaller --icon "assets/icon.ico" ...
```

## 图标设计建议

- 使用简约风格
- 使用黑白蓝配色（与应用主题一致）
- 包含 Token 相关图形（如货币符号、图表等）
- 确保在小尺寸（如 16x16、32x32）下仍然清晰