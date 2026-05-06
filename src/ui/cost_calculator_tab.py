#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
费用计算器标签页
"""
from PyQt6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QGridLayout,
    QLabel, QPushButton, QGroupBox, QSpinBox, QDoubleSpinBox,
    QTabWidget, QProgressBar, QComboBox
)
from PyQt6.QtCore import Qt
import pyqtgraph as pg
import sys
import os

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from core.storage import StorageManager
from core.cost_calculator import CostCalculator
from core.models import CostCalculatorConfig


class CostCalculatorTab(QWidget):
    """费用计算器标签页"""
    
    def __init__(self, storage: StorageManager):
        super().__init__()
        self.storage = storage
        self.time_granularity = "day"  # day 或 hour
        self._init_ui()
        self.refresh_data()
    
    def _init_ui(self):
        """初始化界面"""
        layout = QVBoxLayout(self)
        layout.setSpacing(12)
        layout.setContentsMargins(16, 16, 16, 16)
        
        # 输入区域
        input_group = QGroupBox("📊 参数设置")
        input_layout = QGridLayout()
        input_layout.setSpacing(12)
        
        # 使用时长
        input_layout.addWidget(QLabel("使用时长（小时）:"), 0, 0)
        self.hours_spin = QDoubleSpinBox()
        self.hours_spin.setRange(0.01, 8760.0)
        self.hours_spin.setValue(24)
        self.hours_spin.setSingleStep(1)
        self.hours_spin.valueChanged.connect(self._on_input_changed)
        input_layout.addWidget(self.hours_spin, 0, 1)
        
        # 请求次数
        input_layout.addWidget(QLabel("请求次数:"), 1, 0)
        self.requests_spin = QSpinBox()
        self.requests_spin.setRange(0, 999999999)
        self.requests_spin.setValue(1000)
        self.requests_spin.setSingleStep(100)
        self.requests_spin.valueChanged.connect(self._on_input_changed)
        input_layout.addWidget(self.requests_spin, 1, 1)
        
        # Token 量
        input_layout.addWidget(QLabel("总 Token 量:"), 2, 0)
        self.tokens_spin = QSpinBox()
        self.tokens_spin.setRange(0, 999999999)
        self.tokens_spin.setValue(1000000)
        self.tokens_spin.setSingleStep(100000)
        self.tokens_spin.valueChanged.connect(self._on_input_changed)
        input_layout.addWidget(self.tokens_spin, 2, 1)
        
        input_group.setLayout(input_layout)
        layout.addWidget(input_group)
        
        # 价格设置
        price_group = QGroupBox("💰 价格配置")
        price_layout = QGridLayout()
        price_layout.setSpacing(12)
        
        # 模式A
        price_layout.addWidget(QLabel("单次请求价格（元）:"), 0, 0)
        self.mode_a_price_spin = QDoubleSpinBox()
        self.mode_a_price_spin.setRange(0, 1000)
        self.mode_a_price_spin.setValue(0.001)
        self.mode_a_price_spin.setDecimals(4)
        self.mode_a_price_spin.setSingleStep(0.001)
        self.mode_a_price_spin.valueChanged.connect(self._on_price_changed)
        price_layout.addWidget(self.mode_a_price_spin, 0, 1)
        
        # 模式B
        price_layout.addWidget(QLabel("未命中缓存单价（元/百万token）:"), 1, 0)
        self.mode_b_miss_spin = QDoubleSpinBox()
        self.mode_b_miss_spin.setRange(0, 1000)
        self.mode_b_miss_spin.setValue(10.0)
        self.mode_b_miss_spin.setSingleStep(1)
        self.mode_b_miss_spin.valueChanged.connect(self._on_price_changed)
        price_layout.addWidget(self.mode_b_miss_spin, 1, 1)
        
        price_layout.addWidget(QLabel("命中缓存单价（元/百万token）:"), 2, 0)
        self.mode_b_hit_spin = QDoubleSpinBox()
        self.mode_b_hit_spin.setRange(0, 1000)
        self.mode_b_hit_spin.setValue(2.0)
        self.mode_b_hit_spin.setSingleStep(0.5)
        self.mode_b_hit_spin.valueChanged.connect(self._on_price_changed)
        price_layout.addWidget(self.mode_b_hit_spin, 2, 1)
        
        price_layout.addWidget(QLabel("输出单价（元/百万token）:"), 3, 0)
        self.mode_b_output_spin = QDoubleSpinBox()
        self.mode_b_output_spin.setRange(0, 1000)
        self.mode_b_output_spin.setValue(30.0)
        self.mode_b_output_spin.setSingleStep(5)
        self.mode_b_output_spin.valueChanged.connect(self._on_price_changed)
        price_layout.addWidget(self.mode_b_output_spin, 3, 1)
        
        price_layout.addWidget(QLabel("缓存命中率（0-1）:"), 4, 0)
        self.cache_hit_spin = QDoubleSpinBox()
        self.cache_hit_spin.setRange(0, 1)
        self.cache_hit_spin.setValue(0.5)
        self.cache_hit_spin.setSingleStep(0.05)
        self.cache_hit_spin.valueChanged.connect(self._on_price_changed)
        price_layout.addWidget(self.cache_hit_spin, 4, 1)
        
        price_group.setLayout(price_layout)
        layout.addWidget(price_group)
        
        # 结果显示
        result_group = QGroupBox("📈 计算结果")
        result_layout = QGridLayout()
        result_layout.setSpacing(12)
        
        # 综合单价
        result_layout.addWidget(QLabel("综合单价（元/百万token）:"), 0, 0)
        self.avg_price_label = QLabel("0.00")
        self.avg_price_label.setStyleSheet("color: #3DAEE9; font-size: 18px; font-weight: bold;")
        result_layout.addWidget(self.avg_price_label, 0, 1)
        
        # Token费用
        result_layout.addWidget(QLabel("Token总费用（元）:"), 1, 0)
        self.token_cost_label = QLabel("0.00")
        self.token_cost_label.setStyleSheet("color: #4CAF50; font-size: 16px; font-weight: bold;")
        result_layout.addWidget(self.token_cost_label, 1, 1)
        
        # 请求费用
        result_layout.addWidget(QLabel("请求总费用（元）:"), 2, 0)
        self.request_cost_label = QLabel("0.00")
        self.request_cost_label.setStyleSheet("color: #FFB300; font-size: 16px; font-weight: bold;")
        result_layout.addWidget(self.request_cost_label, 2, 1)
        
        # 总费用
        result_layout.addWidget(QLabel("总费用（元）:"), 3, 0)
        self.total_cost_label = QLabel("0.00")
        self.total_cost_label.setStyleSheet("color: #64C8FF; font-size: 20px; font-weight: bold;")
        result_layout.addWidget(self.total_cost_label, 3, 1)
        
        # 每小时费用
        result_layout.addWidget(QLabel("每小时费用（元）:"), 4, 0)
        self.hourly_cost_label = QLabel("0.00")
        result_layout.addWidget(self.hourly_cost_label, 4, 1)
        
        # 每日费用
        result_layout.addWidget(QLabel("每日费用（元）:"), 5, 0)
        self.daily_cost_label = QLabel("0.00")
        result_layout.addWidget(self.daily_cost_label, 5, 1)
        
        result_group.setLayout(result_layout)
        layout.addWidget(result_group)
        
        # 图表区域
        chart_tab = QTabWidget()
        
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
        self.trend_plot = pg.PlotWidget()
        self.trend_plot.setBackground("#28282D")
        self.trend_plot.setTitle("费用趋势")
        self.trend_plot.addLegend()
        self.trend_plot.showGrid(x=True, y=True, alpha=0.3)
        trend_layout.addWidget(self.trend_plot)
        
        chart_tab.addTab(trend_container, "📈 费用趋势")
        
        # 对比图
        self.compare_plot = pg.PlotWidget()
        self.compare_plot.setBackground("#28282D")
        self.compare_plot.setTitle("两种模式对比")
        self.compare_plot.addLegend()
        chart_tab.addTab(self.compare_plot, "📊 模式对比")
        
        # 饼图
        self.pie_chart = pg.PlotWidget()
        self.pie_chart.setBackground("#28282D")
        self.pie_chart.setTitle("命中率影响")
        chart_tab.addTab(self.pie_chart, "🥧 命中率分析")
        
        layout.addWidget(chart_tab)
    
    def _get_config(self) -> CostCalculatorConfig:
        """获取当前配置"""
        return CostCalculatorConfig(
            mode_a_request_price=self.mode_a_price_spin.value(),
            mode_b_cache_miss_price=self.mode_b_miss_spin.value(),
            mode_b_cache_hit_price=self.mode_b_hit_spin.value(),
            mode_b_output_price=self.mode_b_output_spin.value(),
            mode_b_cache_hit_rate=self.cache_hit_spin.value()
        )
    
    def _on_input_changed(self):
        """输入参数变化时更新"""
        self.refresh_data()
    
    def _on_price_changed(self):
        """价格变化时更新设置"""
        config = self._get_config()
        settings = self.storage.settings
        settings.cost_config.mode_a_request_price = config.mode_a_request_price
        settings.cost_config.mode_b_cache_miss_price = config.mode_b_cache_miss_price
        settings.cost_config.mode_b_cache_hit_price = config.mode_b_cache_hit_price
        settings.cost_config.mode_b_output_price = config.mode_b_output_price
        settings.cost_config.mode_b_cache_hit_rate = config.mode_b_cache_hit_rate
        self.storage.settings = settings
        self.refresh_data()
    
    def _on_time_granularity_changed(self, index):
        """时间粒度变化"""
        self.time_granularity = "hour" if index == 1 else "day"
        self.refresh_data()
    
    def refresh_data(self):
        """刷新数据"""
        config = self._get_config()
        calculator = CostCalculator(config)
        
        hours = self.hours_spin.value()
        requests = self.requests_spin.value()
        tokens = self.tokens_spin.value()
        
        result = calculator.calculate_combined(hours, requests, tokens)
        
        self.avg_price_label.setText(f"{result['mode_b']['avg_token_price']:.4f}")
        self.token_cost_label.setText(f"{result['mode_b']['total_token_cost']:.4f}")
        self.request_cost_label.setText(f"{result['mode_a']['total_request_cost']:.4f}")
        self.total_cost_label.setText(f"{result['total_combined_cost']:.4f}")
        self.hourly_cost_label.setText(f"{result['hourly_cost_combined']:.4f}")
        self.daily_cost_label.setText(f"{result['daily_cost_combined']:.4f}")
        
        self._update_charts(calculator, result)
    
    def _update_charts(self, calculator, result):
        """更新图表"""
        self._update_trend_chart()
        self._update_compare_chart(result)
        self._update_pie_chart()
    
    def _update_trend_chart(self):
        """更新趋势图"""
        records = self.storage.get_records()
        if len(records) < 2:
            self.trend_plot.clear()
            return
        
        config = self._get_config()
        calculator = CostCalculator(config)
        
        if self.time_granularity == "hour":
            trends = calculator.get_hourly_trends(records)
            labels = [t['hour'] for t in trends]
        else:
            trends = calculator.get_daily_trends(records)
            labels = [t['date'][-5:] for t in trends]
        
        if not trends:
            return
        
        costs = [t['total_cost'] for t in trends]
        
        self.trend_plot.clear()
        self.trend_plot.plot(list(range(len(costs))), costs, pen=pg.mkPen(color='#3DAEE9', width=3), name="费用")
        self.trend_plot.getAxis('bottom').setTicks([list(enumerate(labels))])
    
    def _update_compare_chart(self, result):
        """更新对比图"""
        self.compare_plot.clear()
        
        x = [0, 1]
        mode_a_cost = result['mode_a']['total_request_cost']
        mode_b_cost = result['mode_b']['total_token_cost']
        
        bar1 = pg.BarGraphItem(x=x, height=[mode_a_cost, mode_b_cost], width=0.3, brush='#3DAEE9')
        self.compare_plot.addItem(bar1)
        
        self.compare_plot.getAxis('bottom').setTicks([[(0, "模式A"), (1, "模式B")]])
    
    def _update_pie_chart(self):
        """更新饼图"""
        self.pie_chart.clear()
        
        hit_rate = self.cache_hit_spin.value()
        values = [hit_rate, 1 - hit_rate]
        
        x = [0, 1]
        bar_item = pg.BarGraphItem(x=x, height=values, width=0.5, brush='#4CAF50')
        self.pie_chart.addItem(bar_item)
        
        self.pie_chart.getAxis('bottom').setTicks([[(0, "命中"), (1, "未命中")]])
