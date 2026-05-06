# AI Token 用量监控

一个运行在 macOS 上的 AI Token 用量监控工具，支持 OpenAI、Ollama、Trae、OpenCode 等多种来源的 Token 统计和监控。

## 功能特性

- 📊 **实时监控**: 实时统计 Token 用量（输入/输出/总计）和请求次数
- 🔄 **多平台支持**: 支持 OpenAI、Ollama、Trae、OpenCode 等
- 📈 **统计分析**: 按模型、按时间/日期统计，7天趋势图
- 💰 **双模式费用计算**: 
  - 模式A: 按请求次数计费（元/次）
  - 模式B: 按Token用量计费（元/百万token），支持缓存命中和输出token分别定价
- 📉 **费用可视化**: 费用趋势折线图、两种计费模式对比柱状图、命中率影响分析饼图
- ⚠️ **用量预警**: 支持设置每小时/每日/每月限额，达80%时弹窗+声音预警
- 💸 **当日费用报警**: 可设置当日费用上限，达到80%预警，100%强制报警
- 🖥️ **菜单栏常驻**: 菜单栏悬浮显示当前总 Token 和今日花费
- 💾 **历史记录**: 本地保存历史记录，支持导出 CSV/JSON
- 🎨 **简约科技风**: 黑白蓝配色，适配 macOS 深色模式

## 项目结构

```
ai_token_monitor/
├── src/
│   ├── main.py              # 程序入口
│   ├── core/
│   │   ├── models.py       # 数据模型定义（含费用计算配置）
│   │   ├── storage.py      # 数据存储管理
│   │   ├── monitor.py      # Token 监控器（含费用报警）
│   │   ├── cost_calculator.py # 双模式费用计算器
│   │   └── proxy.py        # mitmproxy 拦截器
│   └── ui/
│       ├── styles.py       # UI 样式定义
│       ├── main_window.py  # 主窗口界面
│       ├── cost_calculator_tab.py # 费用计算器标签页
│       └── tray_icon.py     # 菜单栏托盘图标
├── examples/
│   └── test_monitor.py     # 测试脚本
├── requirements.txt         # Python 依赖
├── build_mac.sh           # macOS 打包脚本
└── README.md              # 项目说明
```

## 安装与运行

### 前置要求

- macOS 10.14+
- Python 3.9+

### 1. 安装依赖

```bash
# 克隆项目
cd /path/to/ai_token_monitor

# 创建虚拟环境
python3 -m venv venv
source venv/bin/activate

# 安装依赖
pip install -r requirements.txt
```

### 2. 运行测试（可选）

```bash
python examples/test_monitor.py
```

### 3. 运行主程序

```bash
python src/main.py
```

### 4. 使用 mitmproxy 拦截 API 请求（可选）

如果需要自动拦截 OpenAI 兼容的 API 请求：

```bash
mitmproxy -s src/core/proxy.py
```

然后在需要代理设置：
- HTTP 代理：`127.0.0.1:8080`
- HTTPS 代理：`127.0.0.1:8080`

## 使用说明

### 1. **仪表盘**: 查看今日用量、请求次数、费用估算，以及7天趋势图

### 2. **费用计算器**: 双模式费用计算
- **模式A**: 按请求次数计费，设置单次价格和使用时长
- **模式B**: 按 Token 用量计费，支持:
  - 缓存命中单价（元/百万token）
  - 缓存未命中单价（元/百万token）
  - 输出token单价（元/百万token）
  - 自定义缓存命中率
- 显示: Token综合单价、总费用、每小时/每日费用
- 包含费用可视化图表（趋势、对比、饼图）

### 3. **历史记录**: 查看所有历史记录，支持按来源筛选、导出 CSV/JSON

### 4. **设置**: 
- 设置每小时/每日/每月的 Token 和请求次数限额
- 设置当日费用上限和预警阈值
- 启用/禁用声音预警

### 5. **当日费用报警**:
- 达到80%: ⚠️ 预警提示
- 达到100%: 🚨 强制报警提示

### 6. **手动添加记录（通过 `TokenMonitor.record_usage()`）

## 打包成 macOS 应用

### 方法一：使用 PyInstaller

```bash
# 安装 PyInstaller
pip install pyinstaller

# 运行打包脚本
chmod +x build_mac.sh
./build_mac.sh
```

打包完成后，应用位于 `dist/AITokenMonitor.app`

### 方法二：手动打包成 DMG 安装包

需要先安装 create-dmg：

```bash
brew install create-dmg
```

然后运行 `build_mac.sh 脚本会自动创建 DMG 文件

## 自定义配置

### 配置文件位置

- 数据存储：`~/.ai_token_monitor/records.json`
- 设置存储：`~/.ai_token_monitor/settings.json`

### 修改模型价格

编辑设置 → settings.model_prices 可以在设置不同模型的价格（每千 Token 价格

## 开发说明

### 手动添加自定义源

要添加新的 API 来源，修改 `src/core/proxy.py` 中的 `_is_openai_compatible` 和 `_process_openai_response` 方法

### 技术栈

- **GUI**: PyQt6
- **图表**: pyqtgraph
- **代理拦截**: mitmproxy
- **数据存储**: JSON

## 许可证

MIT License
