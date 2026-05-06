#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
主窗口界面
"""
import sys
import os
from datetime import datetime

from PyQt6.QtWidgets import (
    QMainWindow, QWidget, QVBoxLayout, QHBoxLayout, QGridLayout,
    QTabWidget, QLabel, QPushButton, QTableWidget, QTableWidgetItem,
    QHeaderView, QSplitter, QComboBox, QMessageBox, QFileDialog,
    QGroupBox, QProgressBar, QSpinBox, QCheckBox, QDoubleSpinBox
)
from PyQt6.QtCore import Qt, QTimer, pyqtSignal, QThread
from PyQt6.QtGui import QIcon, QFont

import pyqtgraph as pg

# 添加项目路径
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from core.storage import StorageManager
from core.monitor import TokenMonitor
from core.models import UsageLimit
from .styles import get_dark_palette, get_dark_stylesheet, DarkThemeColors
from .cost_calculator_tab import CostCalculatorTab


class StatsCard(QWidget):
    """统计卡片组件"""

    def __init__(self, title: str, icon: str = ""):
        super().__init__()
        self.title = title
        self._init_ui()

    def _init_ui(self):
        layout = QVBoxLayout(self)
        layout.setContentsMargins(16, 16, 16, 16)
        layout.setSpacing(8)

        # 标题
        title_label = QLabel(self.title)
        title_label.setStyleSheet(f"""
            font-size: 14px;
            font-weight: 500;
            color: {DarkThemeColors.TEXT_SECONDARY.name()};
        """)
        layout.addWidget(title_label)

        # 数值
        self.value_label = QLabel("0")
        self.value_label.setStyleSheet(f"""
            font-size: 32px;
            font-weight: 700;
            color: {DarkThemeColors.TEXT_PRIMARY.name()};
        """)
        layout.addWidget(self.value_label)

        # 变化
        self.change_label = QLabel("")
        self.change_label.setStyleSheet(f"""
            font-size: 12px;
            color: {DarkThemeColors.SUCCESS.name()};
        """)
        layout.addWidget(self.change_label)

        self.setStyleSheet(f"""
            StatsCard {{
                background-color: {DarkThemeColors.BG_SECONDARY.name()};
                border: 1px solid {DarkThemeColors.BORDER.name()};
                border-radius: 12px;
            }}
        """)

    def set_value(self, value: str, change: str = ""):
        self.value_label.setText(value)
        if change:
            self.change_label.setText(change)
            self.change_label.setVisible(True)
        else:
            self.change_label.setVisible(False)


class DashboardTab(QWidget):
    """仪表盘标签页"""

    def __init__(self, storage: StorageManager):
        super().__init__()
        self.storage = storage
        self.time_granularity = "day"  # day 或 hour
        self._init_ui()
        self.refresh_data()

    def _init_ui(self):
        layout = QVBoxLayout(self)
        layout.setSpacing(16)
        layout.setContentsMargins(16, 16, 16, 16)

        # 统计卡片区域
        stats_layout = QGridLayout()
        stats_layout.setSpacing(12)

        self.today_tokens_card = StatsCard("今日 Token 用量", "📊")
        self.today_requests_card = StatsCard("今日 请求次数", "🔄")
        self.today_cost_card = StatsCard("今日 费用估算", "💸")
        self.total_tokens_card = StatsCard("累计 Token 用量", "📈")

        stats_layout.addWidget(self.today_tokens_card, 0, 0)
        stats_layout.addWidget(self.today_requests_card, 0, 1)
        stats_layout.addWidget(self.today_cost_card, 0, 2)
        stats_layout.addWidget(self.total_tokens_card, 0, 3)

        layout.addLayout(stats_layout)

        # 图表区域
        charts_layout = QHBoxLayout()
        charts_layout.setSpacing(12)

        # 趋势图容器
        trend_container = QWidget()
        trend_layout = QVBoxLayout(trend_container)
        trend_layout.setContentsMargins(0, 0, 0, 0)
        
        # 趋势图标题栏
        trend_header = QHBoxLayout()
        self.time_selector = QComboBox()
        self.time_selector.addItems(["按日期", "按小时"])
        self.time_selector.currentIndexChanged.connect(self._on_time_granularity_changed)
        trend_header.addWidget(QLabel("时间粒度:"))
        trend_header.addWidget(self.time_selector)
        trend_header.addStretch()
        trend_layout.addLayout(trend_header)
        
        # 趋势图
        self.trend_chart = pg.PlotWidget()
        self.trend_chart.setBackground(DarkThemeColors.BG_SECONDARY)
        self.trend_chart.setTitle("Token 用量趋势", color=DarkThemeColors.TEXT_PRIMARY)
        self.trend_chart.addLegend()
        self.trend_chart.showGrid(x=True, y=True, alpha=0.3)
        self.trend_chart.setStyleSheet(f"border: 1px solid {DarkThemeColors.BORDER.name()}; border-radius: 8px;")
        trend_layout.addWidget(self.trend_chart)

        # 模型分布图
        self.model_chart = pg.PlotWidget()
        self.model_chart.setBackground(DarkThemeColors.BG_SECONDARY)
        self.model_chart.setTitle("模型使用分布", color=DarkThemeColors.TEXT_PRIMARY)
        self.model_chart.addLegend()
        self.model_chart.setStyleSheet(f"border: 1px solid {DarkThemeColors.BORDER.name()}; border-radius: 8px;")

        charts_layout.addWidget(trend_container, 2)
        charts_layout.addWidget(self.model_chart, 1)

        layout.addLayout(charts_layout, stretch=1)

    def _on_time_granularity_changed(self, index):
        """时间粒度变化"""
        self.time_granularity = "hour" if index == 1 else "day"
        self.refresh_data()

    def refresh_data(self):
        """刷新数据"""
        # 今日统计
        today_stats = self.storage.get_statistics("day")
        self.today_tokens_card.set_value(f"{today_stats['total_tokens']:,}")
        self.today_requests_card.set_value(f"{today_stats['request_count']:,}")
        self.today_cost_card.set_value(f"${today_stats['cost']:.4f}")

        # 累计统计
        all_stats = self.storage.get_statistics("day")
        total_tokens = sum(r.total_tokens for r in self.storage.get_records())
        self.total_tokens_card.set_value(f"{total_tokens:,}")

        # 趋势图
        if self.time_granularity == "hour":
            trends = self.storage.get_hourly_trends(24)
            labels = [t['hour'] for t in trends]
        else:
            trends = self.storage.get_daily_trends(7)
            labels = [t['date'][-5:] for t in trends]
            
        prompt_tokens = [t['prompt_tokens'] for t in trends]
        completion_tokens = [t['completion_tokens'] for t in trends]
        total_tokens_trend = [t['total_tokens'] for t in trends]

        self.trend_chart.clear()
        x = list(range(len(labels)))
        self.trend_chart.plot(x, prompt_tokens, name="输入", pen=pg.mkPen(color=DarkThemeColors.ACCENT_BLUE, width=3))
        self.trend_chart.plot(x, completion_tokens, name="输出", pen=pg.mkPen(color=DarkThemeColors.SUCCESS, width=3))
        self.trend_chart.plot(x, total_tokens_trend, name="总计", pen=pg.mkPen(color=DarkThemeColors.WARNING, width=3))
        self.trend_chart.getAxis('bottom').setTicks([list(enumerate(labels))])

        # 模型分布图
        model_stats = today_stats['model_stats']
        if model_stats:
            models = list(model_stats.keys())
            tokens = [stat['total_tokens'] for stat in model_stats.values()]

            self.model_chart.clear()
            bar_item = pg.BarGraphItem(x=list(range(len(models))), height=tokens, width=0.6, brush=DarkThemeColors.ACCENT_BLUE)
            self.model_chart.addItem(bar_item)
            self.model_chart.getAxis('bottom').setTicks([list(enumerate(models))])


class HistoryTab(QWidget):
    """历史记录标签页"""

    def __init__(self, storage: StorageManager):
        super().__init__()
        self.storage = storage
        self._init_ui()
        self.refresh_data()

    def _init_ui(self):
        layout = QVBoxLayout(self)
        layout.setSpacing(12)
        layout.setContentsMargins(16, 16, 16, 16)

        # 工具栏
        toolbar_layout = QHBoxLayout()

        self.filter_combo = QComboBox()
        self.filter_combo.addItems(["全部来源", "OpenAI", "Ollama", "Trae", "OpenCode", "Custom"])
        self.filter_combo.currentIndexChanged.connect(self.refresh_data)
        toolbar_layout.addWidget(self.filter_combo)

        toolbar_layout.addStretch()

        export_csv_btn = QPushButton("导出 CSV")
        export_csv_btn.clicked.connect(self.export_csv)
        toolbar_layout.addWidget(export_csv_btn)

        export_json_btn = QPushButton("导出 JSON")
        export_json_btn.clicked.connect(self.export_json)
        toolbar_layout.addWidget(export_json_btn)

        layout.addLayout(toolbar_layout)

        # 表格
        self.table = QTableWidget()
        self.table.setColumnCount(8)
        self.table.setHorizontalHeaderLabels(["时间", "模型", "输入", "输出", "总计", "请求次数", "来源", "费用"])
        self.table.horizontalHeader().setSectionResizeMode(QHeaderView.ResizeMode.Stretch)
        self.table.horizontalHeader().setSectionResizeMode(0, QHeaderView.ResizeMode.ResizeToContents)
        self.table.horizontalHeader().setSectionResizeMode(1, QHeaderView.ResizeMode.ResizeToContents)
        self.table.setAlternatingRowColors(True)
        self.table.setSelectionBehavior(QTableWidget.SelectionBehavior.SelectRows)
        layout.addWidget(self.table)

    def refresh_data(self):
        """刷新数据"""
        filter_source = self.filter_combo.currentText()
        if filter_source == "全部来源":
            filter_source = None

        records = self.storage.get_records(source=filter_source)
        self.table.setRowCount(len(records))

        for row, record in enumerate(records):
            self.table.setItem(row, 0, QTableWidgetItem(record.timestamp.strftime("%Y-%m-%d %H:%M:%S")))
            self.table.setItem(row, 1, QTableWidgetItem(record.model))
            self.table.setItem(row, 2, QTableWidgetItem(f"{record.prompt_tokens:,}"))
            self.table.setItem(row, 3, QTableWidgetItem(f"{record.completion_tokens:,}"))
            self.table.setItem(row, 4, QTableWidgetItem(f"{record.total_tokens:,}"))
            self.table.setItem(row, 5, QTableWidgetItem(f"{record.request_count:,}"))
            self.table.setItem(row, 6, QTableWidgetItem(record.source))
            self.table.setItem(row, 7, QTableWidgetItem(f"${record.cost:.4f}"))

            for col in range(8):
                item = self.table.item(row, col)
                if item:
                    item.setTextAlignment(Qt.AlignmentFlag.AlignCenter)

    def export_csv(self):
        """导出CSV"""
        filepath, _ = QFileDialog.getSaveFileName(
            self, "导出 CSV", f"token_usage_{datetime.now().strftime('%Y%m%d')}.csv", "CSV Files (*.csv)"
        )
        if filepath:
            filter_source = self.filter_combo.currentText()
            if filter_source == "全部来源":
                filter_source = None
            records = self.storage.get_records(source=filter_source)
            self.storage.export_csv(filepath, records)
            QMessageBox.information(self, "成功", "导出成功！")

    def export_json(self):
        """导出JSON"""
        filepath, _ = QFileDialog.getSaveFileName(
            self, "导出 JSON", f"token_usage_{datetime.now().strftime('%Y%m%d')}.json", "JSON Files (*.json)"
        )
        if filepath:
            filter_source = self.filter_combo.currentText()
            if filter_source == "全部来源":
                filter_source = None
            records = self.storage.get_records(source=filter_source)
            self.storage.export_json(filepath, records)
            QMessageBox.information(self, "成功", "导出成功！")


class SettingsTab(QWidget):
    """设置标签页"""

    def __init__(self, storage: StorageManager):
        super().__init__()
        self.storage = storage
        self._init_ui()
        self.load_settings()

    def _init_ui(self):
        layout = QVBoxLayout(self)
        layout.setSpacing(16)
        layout.setContentsMargins(16, 16, 16, 16)

        # 限额设置
        limits_group = QGroupBox("用量限额")
        limits_layout = QGridLayout()
        limits_layout.setSpacing(12)

        # 每小时限额
        limits_layout.addWidget(QLabel("每小时限额:"), 0, 0)
        self.hourly_token_spin = self._create_spin_box()
        self.hourly_request_spin = self._create_spin_box()
        limits_layout.addWidget(QLabel("Token:"), 0, 1)
        limits_layout.addWidget(self.hourly_token_spin, 0, 2)
        limits_layout.addWidget(QLabel("请求:"), 0, 3)
        limits_layout.addWidget(self.hourly_request_spin, 0, 4)

        # 每日限额
        limits_layout.addWidget(QLabel("每日限额:"), 1, 0)
        self.daily_token_spin = self._create_spin_box()
        self.daily_request_spin = self._create_spin_box()
        limits_layout.addWidget(QLabel("Token:"), 1, 1)
        limits_layout.addWidget(self.daily_token_spin, 1, 2)
        limits_layout.addWidget(QLabel("请求:"), 1, 3)
        limits_layout.addWidget(self.daily_request_spin, 1, 4)

        # 每月限额
        limits_layout.addWidget(QLabel("每月限额:"), 2, 0)
        self.monthly_token_spin = self._create_spin_box()
        self.monthly_request_spin = self._create_spin_box()
        limits_layout.addWidget(QLabel("Token:"), 2, 1)
        limits_layout.addWidget(self.monthly_token_spin, 2, 2)
        limits_layout.addWidget(QLabel("请求:"), 2, 3)
        limits_layout.addWidget(self.monthly_request_spin, 2, 4)

        limits_layout.setColumnStretch(5, 1)
        limits_group.setLayout(limits_layout)
        layout.addWidget(limits_group)

        # 费用报警设置
        cost_warning_group = QGroupBox("费用报警设置")
        cost_warning_layout = QGridLayout()
        cost_warning_layout.setSpacing(12)

        cost_warning_layout.addWidget(QLabel("当日费用上限（元）:"), 0, 0)
        self.daily_cost_limit_spin = QDoubleSpinBox()
        self.daily_cost_limit_spin.setRange(0, 9999999.99)
        self.daily_cost_limit_spin.setValue(100.0)
        self.daily_cost_limit_spin.setSingleStep(10.0)
        cost_warning_layout.addWidget(self.daily_cost_limit_spin, 0, 1)

        cost_warning_layout.addWidget(QLabel("80%预警阈值:"), 1, 0)
        self.cost_warning_threshold_spin = QDoubleSpinBox()
        self.cost_warning_threshold_spin.setRange(0.1, 1.0)
        self.cost_warning_threshold_spin.setValue(0.8)
        self.cost_warning_threshold_spin.setSingleStep(0.05)
        cost_warning_layout.addWidget(self.cost_warning_threshold_spin, 1, 1)

        cost_warning_layout.setColumnStretch(2, 1)
        cost_warning_group.setLayout(cost_warning_layout)
        layout.addWidget(cost_warning_group)

        # 预警设置
        warning_group = QGroupBox("预警设置")
        warning_layout = QVBoxLayout()
        self.sound_enabled = self._create_checkbox("启用声音预警")
        warning_layout.addWidget(self.sound_enabled)
        warning_group.setLayout(warning_layout)
        layout.addWidget(warning_group)

        layout.addStretch()

        # 保存按钮
        save_btn = QPushButton("保存设置")
        save_btn.clicked.connect(self.save_settings)
        layout.addWidget(save_btn)

    def _create_spin_box(self):
        spin = QSpinBox()
        spin.setRange(0, 999999999)
        spin.setSingleStep(1000)
        spin.setMinimumWidth(150)
        return spin

    def _create_checkbox(self, text):
        return QCheckBox(text)

    def load_settings(self):
        """加载设置"""
        settings = self.storage.settings

        if "hourly" in settings.limits:
            limit = settings.limits["hourly"]
            self.hourly_token_spin.setValue(limit.token_limit or 0)
            self.hourly_request_spin.setValue(limit.request_limit or 0)

        if "daily" in settings.limits:
            limit = settings.limits["daily"]
            self.daily_token_spin.setValue(limit.token_limit or 0)
            self.daily_request_spin.setValue(limit.request_limit or 0)

        if "monthly" in settings.limits:
            limit = settings.limits["monthly"]
            self.monthly_token_spin.setValue(limit.token_limit or 0)
            self.monthly_request_spin.setValue(limit.request_limit or 0)

        self.sound_enabled.setChecked(settings.sound_enabled)
        
        # 费用设置
        self.daily_cost_limit_spin.setValue(settings.cost_config.daily_cost_limit)
        self.cost_warning_threshold_spin.setValue(settings.cost_config.daily_cost_warning_threshold)

    def save_settings(self):
        """保存设置"""
        settings = self.storage.settings

        # 每小时
        if self.hourly_token_spin.value() > 0 or self.hourly_request_spin.value() > 0:
            settings.limits["hourly"] = UsageLimit(
                limit_type="hourly",
                token_limit=int(self.hourly_token_spin.value()) if self.hourly_token_spin.value() > 0 else None,
                request_limit=int(self.hourly_request_spin.value()) if self.hourly_request_spin.value() > 0 else None
            )

        # 每日
        if self.daily_token_spin.value() > 0 or self.daily_request_spin.value() > 0:
            settings.limits["daily"] = UsageLimit(
                limit_type="daily",
                token_limit=int(self.daily_token_spin.value()) if self.daily_token_spin.value() > 0 else None,
                request_limit=int(self.daily_request_spin.value()) if self.daily_request_spin.value() > 0 else None
            )

        # 每月
        if self.monthly_token_spin.value() > 0 or self.monthly_request_spin.value() > 0:
            settings.limits["monthly"] = UsageLimit(
                limit_type="monthly",
                token_limit=int(self.monthly_token_spin.value()) if self.monthly_token_spin.value() > 0 else None,
                request_limit=int(self.monthly_request_spin.value()) if self.monthly_request_spin.value() > 0 else None
            )

        settings.sound_enabled = self.sound_enabled.isChecked()
        
        # 费用设置
        settings.cost_config.daily_cost_limit = self.daily_cost_limit_spin.value()
        settings.cost_config.daily_cost_warning_threshold = self.cost_warning_threshold_spin.value()

        self.storage.settings = settings
        QMessageBox.information(self, "成功", "设置已保存！")


class MainWindow(QMainWindow):
    """主窗口"""

    def __init__(self):
        super().__init__()
        self.storage = StorageManager()
        self.monitor = TokenMonitor(self.storage)

        self._init_ui()
        self._setup_callbacks()
        self._start_timer()

    def _init_ui(self):
        self.setWindowTitle("token 监视器")
        self.setMinimumSize(1200, 800)

        # 设置主题
        self.setPalette(get_dark_palette())
        self.setStyleSheet(get_dark_stylesheet())

        # 中央组件
        central_widget = QWidget()
        self.setCentralWidget(central_widget)

        layout = QVBoxLayout(central_widget)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(0)

        # 标签页
        self.tab_widget = QTabWidget()
        self.dashboard_tab = DashboardTab(self.storage)
        self.cost_calculator_tab = CostCalculatorTab(self.storage)
        self.history_tab = HistoryTab(self.storage)
        self.settings_tab = SettingsTab(self.storage)

        self.tab_widget.addTab(self.dashboard_tab, "仪表盘")
        self.tab_widget.addTab(self.cost_calculator_tab, "费用计算器")
        self.tab_widget.addTab(self.history_tab, "历史记录")
        self.tab_widget.addTab(self.settings_tab, "设置")

        layout.addWidget(self.tab_widget)

    def _setup_callbacks(self):
        """设置回调"""
        self.monitor.add_record_callback(self._on_new_record)
        self.monitor.add_warning_callback(self._on_warning)
        self.monitor.add_cost_warning_callback(self._on_cost_warning)

    def _start_timer(self):
        """启动定时刷新"""
        self.timer = QTimer()
        self.timer.timeout.connect(self._refresh_all)
        self.timer.start(5000)  # 5秒刷新一次

    def _refresh_all(self):
        """刷新所有数据"""
        self.dashboard_tab.refresh_data()
        self.cost_calculator_tab.refresh_data()

    def _on_new_record(self, record):
        """新记录回调"""
        self.dashboard_tab.refresh_data()
        self.history_tab.refresh_data()
        self.cost_calculator_tab.refresh_data()

    def _on_warning(self, warning_data):
        """预警回调"""
        limit_type = warning_data['limit_type']
        metric = "请求次数" if warning_data['metric'] == "request_count" else "Token 用量"
        current = warning_data['current']
        limit = warning_data['limit']
        ratio = warning_data['ratio']

        msg = f"⚠️ {limit_type} {metric}预警!\n当前: {current:,}\n限额: {limit:,}\n使用率: {ratio:.1%}"
        QMessageBox.warning(self, "用量预警", msg)

        # 播放声音
        if self.storage.settings.sound_enabled:
            try:
                import subprocess
                subprocess.run(['afplay', '/System/Library/Sounds/Glass.aiff'])
            except Exception:
                pass
    
    def _on_cost_warning(self, warning_data):
        """费用预警回调"""
        current_cost = warning_data['current_cost']
        limit = warning_data['limit']
        warning_level = warning_data['warning_level']
        
        if warning_level == 1:
            msg = f"⚠️ 当日费用预警!\n当前费用: ¥{current_cost:.2f}\n限额: ¥{limit:.2f}\n使用率: {current_cost/limit:.1%}"
            QMessageBox.warning(self, "费用预警", msg)
        elif warning_level == 2:
            msg = f"🚨 当日费用超限!\n当前费用: ¥{current_cost:.2f}\n限额: ¥{limit:.2f}\n使用率: {current_cost/limit:.1%}"
            QMessageBox.critical(self, "费用超限", msg)
            
        # 播放声音
        if self.storage.settings.sound_enabled:
            try:
                import subprocess
                subprocess.run(['afplay', '/System/Library/Sounds/Glass.aiff'])
            except Exception:
                pass
