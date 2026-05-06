#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
API拦截和预警管理模块
"""
from datetime import datetime, timedelta
from typing import Dict, Optional, Callable
import threading
import queue

from .models import TokenUsageRecord, AppSettings
from .storage import StorageManager
from .cost_calculator import CostCalculator


class TokenMonitor:
    """Token监控器"""

    def __init__(self, storage: StorageManager):
        self.storage = storage
        self.warning_callbacks: list = []
        self.cost_warning_callbacks: list = []
        self.record_callbacks: list = []
        self._lock = threading.Lock()
        self._last_daily_cost_warning_level: int = 0  # 0: 无, 1: 80%, 2: 100%

    def add_warning_callback(self, callback: Callable):
        """添加预警回调"""
        self.warning_callbacks.append(callback)
    
    def add_cost_warning_callback(self, callback: Callable):
        """添加费用预警回调"""
        self.cost_warning_callbacks.append(callback)

    def add_record_callback(self, callback: Callable):
        """添加记录回调"""
        self.record_callbacks.append(callback)

    def record_usage(self, model: str, prompt_tokens: int, completion_tokens: int,
                      source: str = "", endpoint: str = "") -> TokenUsageRecord:
        """记录Token使用"""
        total_tokens = prompt_tokens + completion_tokens

        # 计算费用
        settings = self.storage.settings
        price = settings.model_prices.get(model, settings.model_prices.get("default", {}))
        prompt_price = price.get("prompt", 0.0)
        completion_price = price.get("completion", 0.0)
        cost = (prompt_tokens / 1000 * prompt_price) + (completion_tokens / 1000 * completion_price)

        record = TokenUsageRecord(
            model=model,
            prompt_tokens=prompt_tokens,
            completion_tokens=completion_tokens,
            total_tokens=total_tokens,
            source=source,
            endpoint=endpoint,
            cost=cost
        )

        with self._lock:
            self.storage.add_record(record)

        # 触发记录回调
        for callback in self.record_callbacks:
            try:
                callback(record)
            except Exception as e:
                print(f"记录回调失败: {e}")

        # 检查预警检查
        self._check_limits()
        self._check_daily_cost()

        return record

    def _check_limits(self):
        """检查限额并触发预警"""
        settings = self.storage.settings
        now = datetime.now()

        for limit_type, limit in settings.limits.items():
            if limit_type == "hourly":
                start = now - timedelta(hours=1)
            elif limit_type == "daily":
                start = now.replace(hour=0, minute=0, second=0, microsecond=0)
            elif limit_type == "monthly":
                start = now.replace(day=1, hour=0, minute=0, second=0, microsecond=0)
            else:
                continue

            stats = self.storage.get_statistics(limit_type[:-2] if limit_type.endswith("ly") else limit_type)

            # 检查请求次数
            if limit.request_limit:
                request_ratio = stats["request_count"] / limit.request_limit
                if request_ratio >= limit.warning_threshold:
                    self._trigger_warning(
                    limit_type, "request_count", stats["request_count"],
                    limit.request_limit, request_ratio
                )

            # 检查Token用量
            if limit.token_limit:
                token_ratio = stats["total_tokens"] / limit.token_limit
                if token_ratio >= limit.warning_threshold:
                    self._trigger_warning(
                        limit_type, "total_tokens", stats["total_tokens"],
                        limit.token_limit, token_ratio
                    )
    
    def _check_daily_cost(self):
        """检查当日花费并触发预警"""
        settings = self.storage.settings
        config = settings.cost_config
        
        # 获取今日统计
        today_stats = self.storage.get_statistics("day")
        
        # 使用费用计算器计算今日实际费用
        today_records = self.storage.get_records(
            start_time=datetime.now().replace(hour=0, minute=0, second=0, microsecond=0)
        )
        calculator = CostCalculator(config)
        cost_result = calculator.calculate_from_records(today_records)
        daily_cost = cost_result["total_combined_cost"]
        
        # 检查是否超过限制
        cost_ratio = daily_cost / config.daily_cost_limit if config.daily_cost_limit > 0 else 0
        
        warning_level = 0
        if cost_ratio >= 1.0:
            warning_level = 2
        elif cost_ratio >= config.daily_cost_warning_threshold:
            warning_level = 1
        
        # 只在警告等级提升时才触发预警
        if warning_level > self._last_daily_cost_warning_level:
            self._last_daily_cost_warning_level = warning_level
            self._trigger_cost_warning(daily_cost, config.daily_cost_limit, warning_level)
    
    def reset_daily_warning_level(self):
        """重置每日警告等级（每天凌晨0点调用）"""
        self._last_daily_cost_warning_level = 0

    def _trigger_warning(self, limit_type: str, metric: str, current: int, limit: int, ratio: float):
        """触发预警"""
        for callback in self.warning_callbacks:
            try:
                callback({
                    "limit_type": limit_type,
                    "metric": metric,
                    "current": current,
                    "limit": limit,
                    "ratio": ratio
                })
            except Exception as e:
                print(f"预警回调失败: {e}")
    
    def _trigger_cost_warning(self, current_cost: float, limit: float, warning_level: int):
        """触发费用预警"""
        for callback in self.cost_warning_callbacks:
            try:
                callback({
                    "current_cost": current_cost,
                    "limit": limit,
                    "warning_level": warning_level
                })
            except Exception as e:
                print(f"费用预警回调失败: {e}")
