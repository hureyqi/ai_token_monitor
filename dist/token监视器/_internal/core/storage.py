#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
数据存储管理模块
"""
import json
import os
from datetime import datetime, timedelta
from typing import Dict, List, Optional
import csv

from .models import TokenUsageRecord, AppSettings


class StorageManager:
    """存储管理器"""

    def __init__(self, data_dir: str = None):
        if data_dir is None:
            # 默认数据目录：用户主目录/.ai_token_monitor
            home = os.path.expanduser("~")
            self.data_dir = os.path.join(home, ".ai_token_monitor")
        else:
            self.data_dir = data_dir

        os.makedirs(self.data_dir, exist_ok=True)
        self.records_file = os.path.join(self.data_dir, "records.json")
        self.settings_file = os.path.join(self.data_dir, "settings.json")

        self._records: List[TokenUsageRecord] = []
        self._settings: AppSettings = AppSettings()
        self._load()

    def _load(self):
        """加载数据"""
        # 加载记录
        if os.path.exists(self.records_file):
            try:
                with open(self.records_file, 'r', encoding='utf-8') as f:
                    data = json.load(f)
                    self._records = [TokenUsageRecord.from_dict(r) for r in data]
            except Exception:
                self._records = []

        # 加载设置
        if os.path.exists(self.settings_file):
            try:
                with open(self.settings_file, 'r', encoding='utf-8') as f:
                    data = json.load(f)
                    self._settings = AppSettings.from_dict(data)
            except Exception:
                self._settings = AppSettings()

    def _save(self):
        """保存数据"""
        # 保存记录
        try:
            with open(self.records_file, 'w', encoding='utf-8') as f:
                json.dump([r.to_dict() for r in self._records], f, ensure_ascii=False, indent=2)
        except Exception as e:
            print(f"保存记录失败: {e}")

        # 保存设置
        try:
            with open(self.settings_file, 'w', encoding='utf-8') as f:
                json.dump(self._settings.to_dict(), f, ensure_ascii=False, indent=2)
        except Exception as e:
            print(f"保存设置失败: {e}")

    def add_record(self, record: TokenUsageRecord):
        """添加使用记录"""
        self._records.append(record)
        self._save()

    def get_records(self, start_time: Optional[datetime] = None,
                    end_time: Optional[datetime] = None,
                    source: Optional[str] = None,
                    model: Optional[str] = None) -> List[TokenUsageRecord]:
        """获取记录"""
        records = self._records.copy()

        if start_time:
            records = [r for r in records if r.timestamp >= start_time]
        if end_time:
            records = [r for r in records if r.timestamp <= end_time]
        if source:
            records = [r for r in records if r.source == source]
        if model:
            records = [r for r in records if r.model == model]

        return sorted(records, key=lambda x: x.timestamp, reverse=True)

    def get_statistics(self, period: str = "day") -> Dict:
        """获取统计数据
        period: hour, day, week, month
        """
        now = datetime.now()
        if period == "hour":
            start = now - timedelta(hours=1)
        elif period == "day":
            start = now.replace(hour=0, minute=0, second=0, microsecond=0)
        elif period == "week":
            start = now - timedelta(days=7)
        elif period == "month":
            start = now.replace(day=1, hour=0, minute=0, second=0, microsecond=0)
        else:
            start = now - timedelta(days=30)

        records = self.get_records(start_time=start)

        total_prompt = sum(r.prompt_tokens for r in records)
        total_completion = sum(r.completion_tokens for r in records)
        total_tokens = sum(r.total_tokens for r in records)
        total_requests = sum(r.request_count for r in records)
        total_cost = sum(r.cost for r in records)

        # 按模型统计
        model_stats = {}
        for r in records:
            if r.model not in model_stats:
                model_stats[r.model] = {
                    "prompt_tokens": 0,
                    "completion_tokens": 0,
                    "total_tokens": 0,
                    "request_count": 0,
                    "cost": 0.0
                }
            model_stats[r.model]["prompt_tokens"] += r.prompt_tokens
            model_stats[r.model]["completion_tokens"] += r.completion_tokens
            model_stats[r.model]["total_tokens"] += r.total_tokens
            model_stats[r.model]["request_count"] += r.request_count
            model_stats[r.model]["cost"] += r.cost

        # 按来源统计
        source_stats = {}
        for r in records:
            if r.source not in source_stats:
                source_stats[r.source] = {
                    "prompt_tokens": 0,
                    "completion_tokens": 0,
                    "total_tokens": 0,
                    "request_count": 0,
                    "cost": 0.0
                }
            source_stats[r.source]["prompt_tokens"] += r.prompt_tokens
            source_stats[r.source]["completion_tokens"] += r.completion_tokens
            source_stats[r.source]["total_tokens"] += r.total_tokens
            source_stats[r.source]["request_count"] += r.request_count
            source_stats[r.source]["cost"] += r.cost

        return {
            "period": period,
            "start_time": start,
            "end_time": now,
            "prompt_tokens": total_prompt,
            "completion_tokens": total_completion,
            "total_tokens": total_tokens,
            "request_count": total_requests,
            "cost": total_cost,
            "model_stats": model_stats,
            "source_stats": source_stats
        }

    def get_daily_trends(self, days: int = 7) -> List[Dict]:
        """获取近N天的趋势数据"""
        trends = []
        now = datetime.now()

        for i in range(days):
            date = now - timedelta(days=days - 1 - i)
            day_start = date.replace(hour=0, minute=0, second=0, microsecond=0)
            day_end = date.replace(hour=23, minute=59, second=59, microsecond=999999)

            records = self.get_records(start_time=day_start, end_time=day_end)
            trends.append({
                "date": day_start.date().isoformat(),
                "prompt_tokens": sum(r.prompt_tokens for r in records),
                "completion_tokens": sum(r.completion_tokens for r in records),
                "total_tokens": sum(r.total_tokens for r in records),
                "request_count": sum(r.request_count for r in records),
                "cost": sum(r.cost for r in records)
            })

        return trends

    def get_hourly_trends(self, hours: int = 24) -> List[Dict]:
        """获取近N小时的趋势数据"""
        trends = []
        now = datetime.now()

        for i in range(hours):
            hour_start = now - timedelta(hours=hours - 1 - i)
            hour_start = hour_start.replace(minute=0, second=0, microsecond=0)
            hour_end = hour_start + timedelta(hours=1)

            records = self.get_records(start_time=hour_start, end_time=hour_end)
            trends.append({
                "hour": f"{hour_start.hour:02d}:00",
                "prompt_tokens": sum(r.prompt_tokens for r in records),
                "completion_tokens": sum(r.completion_tokens for r in records),
                "total_tokens": sum(r.total_tokens for r in records),
                "request_count": sum(r.request_count for r in records),
                "cost": sum(r.cost for r in records)
            })

        return trends

    @property
    def settings(self) -> AppSettings:
        """获取设置"""
        return self._settings

    @settings.setter
    def settings(self, value: AppSettings):
        """设置设置"""
        self._settings = value
        self._save()

    def export_csv(self, filepath: str, records: Optional[List[TokenUsageRecord]] = None):
        """导出为CSV"""
        if records is None:
            records = self._records

        with open(filepath, 'w', encoding='utf-8-sig', newline='') as f:
            writer = csv.DictWriter(f, fieldnames=[
                "timestamp", "model", "prompt_tokens", "completion_tokens",
                "total_tokens", "request_count", "source", "endpoint", "cost"
            ])
            writer.writeheader()
            for r in records:
                writer.writerow({
                    "timestamp": r.timestamp.isoformat(),
                    "model": r.model,
                    "prompt_tokens": r.prompt_tokens,
                    "completion_tokens": r.completion_tokens,
                    "total_tokens": r.total_tokens,
                    "request_count": r.request_count,
                    "source": r.source,
                    "endpoint": r.endpoint,
                    "cost": r.cost
                })

    def export_json(self, filepath: str, records: Optional[List[TokenUsageRecord]] = None):
        """导出为JSON"""
        if records is None:
            records = self._records

        with open(filepath, 'w', encoding='utf-8') as f:
            json.dump([r.to_dict() for r in records], f, ensure_ascii=False, indent=2)
