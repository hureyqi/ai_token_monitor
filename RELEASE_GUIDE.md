# Token 监视器 - Windows 版本发布指南

## 方法一：本地构建（推荐在 Windows 电脑上使用）

### 前置要求
1. Windows 10 或更高版本
2. Python 3.10 或更高版本（安装时请勾选 "Add Python to PATH"）
3. 约 500MB 可用磁盘空间

### 构建步骤

1. **安装 Python**
   - 从 https://www.python.org/downloads/ 下载 Python 3.10+
   - 运行安装程序，**务必勾选 "Add Python to PATH"**
   - 完成安装

2. **下载项目**
   - 确保项目已完整下载到电脑上

3. **运行构建脚本**
   - 双击 `build_windows.bat`
   - 或在命令行中运行：
     ```cmd
     cd ai_token_monitor
     build_windows.bat
     ```

4. **等待构建完成**
   - 首次构建可能需要 5-10 分钟
   - 构建过程中会自动下载依赖

5. **获取构建产物**
   - 构建完成后，在 `dist\token监视器` 文件夹中找到程序

---

## 方法二：使用 GitHub Actions 自动构建（最简单）

### 如果你想在 GitHub 上构建

1. **准备项目**
   - 将项目推送到 GitHub 仓库

2. **创建 GitHub Actions 工作流**
   - 项目已包含 `.github/workflows/build.yml` 文件
   - 推送到 GitHub 后会自动触发构建

3. **下载构建产物**
   - 进入 GitHub 仓库的 Actions 页面
   - 找到最新的构建工作流
   - 在 Artifacts 部分下载 `token-monitor-windows`

---

## 发布包说明

### 构建产物结构

```
dist\token监视器\
├── token监视器.exe          # 主程序（双击运行）
└── _internal\               # 依赖库文件夹（不要删除）
    ├── PyQt6\
    ├── numpy\
    ├── mitmproxy\
    └── ...
```

### 如何发布

#### 选项 A：发布为压缩包（推荐）
1. 将 `dist\token监视器` 整个文件夹压缩为 ZIP
2. 命名为 `token-monitor-windows-v1.0.0.zip`
3. 发布压缩包

#### 选项 B：使用 NSIS 创建安装程序
1. 下载安装 NSIS：https://nsis.sourceforge.io/
2. 使用项目中的 `installer.nsi` 脚本
3. 运行：
   ```cmd
   "C:\Program Files (x86)\NSIS\makensis.exe" installer.nsi
   ```
4. 生成的 `token监视器_Setup.exe` 即为安装包

---

## 首次运行说明

### Windows 安全警告
1. 首次运行时，Windows 可能显示安全警告
2. 点击「更多信息」
3. 点击「仍要运行」

### 杀毒软件误报
- 某些杀毒软件可能误报
- 请将程序添加到信任列表

### 程序启动
- 双击 `token监视器.exe` 即可启动
- 首次启动可能需要 5-10 秒加载

---

## 故障排除

### 问题 1：构建时提示找不到 Python
**解决方法：**
- 确保 Python 已安装并添加到 PATH
- 重启命令行窗口
- 验证安装：`python --version`

### 问题 2：构建失败，提示缺少模块
**解决方法：**
- 确保网络连接正常
- 重新运行 `build_windows.bat`
- 或手动安装：`pip install -r requirements.txt`

### 问题 3：程序启动失败
**解决方法：**
- 检查 `_internal` 文件夹是否完整
- 确保所有文件都在同一目录
- 尝试以管理员身份运行

### 问题 4：界面显示异常
**解决方法：**
- 确保显卡驱动正常
- 检查系统 DPI 设置

---

## 测试清单

发布前请测试以下功能：

- [ ] 程序可以正常启动
- [ ] 主界面显示正常
- [ ] 可以手动添加 Token 记录
- [ ] 费用计算器功能正常
- [ ] 历史记录功能正常
- [ ] 设置可以保存和加载
- [ ] 图表显示正常
- [ ] 托盘图标功能正常
- [ ] 退出功能正常

---

## 版本发布建议

### 版本号格式
建议使用语义化版本号：`v主版本.次版本.修订号`
例如：`v1.0.0`、`v1.1.0`、`v1.1.1`

### 发布内容
- [ ] Windows 压缩包
- [ ] Windows 安装程序（可选）
- [ ] 更新日志
- [ ] 使用说明

---

## 相关文件

- [BUILD_GUIDE.md](BUILD_GUIDE.md) - 完整的跨平台构建指南
- [WINDOWS_BUILD.md](WINDOWS_BUILD.md) - Windows 详细打包说明
- [README.md](README.md) - 项目功能说明
