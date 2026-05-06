#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
双模式费用计算器
"""
from typing import Dict, Any, List, Optional
from datetime import datetime, timedelta
from .models import CostCalculatorConfig, TokenUsageRecord


class CostCalculator:
    """双模式费用计算器"""
    
    def __init__(self, config: CostCalculatorConfig):
        self.config = config
    
    def calculate_mode_a(self, hours: float, request_count: int) -> Dict[str, float]:
        """
        模式A：按请求次数计费
        
        Args:
            hours: 使用时长（小时）
            request_count: 请求次数
            
        Returns:
            费用统计字典
        """
        total_request_cost = request_count * self.config.mode_a_request_price
        hourly_cost = total_request_cost / hours if hours > 0 else 0
        daily_cost = hourly_cost * 24
        
        return {
            "total_request_cost": total_request_cost,
            "hourly_cost": hourly_cost,
            "daily_cost": daily_cost
        }
    
    def calculate_mode_b(self, hours: float, total_tokens: int) -> Dict[str, float]:
        """
        模式B：按 Token 用量计费
        
        Args:
            hours: 使用时长（小时）
            total_tokens: 总 Token 量
            
        Returns:
            费用统计字典
        """
        # 计算缓存命中和未命中的 Token 量
        cache_hit_tokens = int(total_tokens * self.config.mode_b_cache_hit_rate)
        cache_miss_tokens = total_tokens - cache_hit_tokens
        
        # 计算输入费用（按 Token 计费）
        input_cache_hit_cost = (cache_hit_tokens / 1000000) * self.config.mode_b_cache_hit_price
        input_cache_miss_cost = (cache_miss_tokens / 1000000) * self.config.mode_b_cache_miss_price
        total_input_cost = input_cache_hit_cost + input_cache_miss_cost
        
        # 输出费用（简化处理，实际应按 completion tokens 计算）
        # 这里假设输入输出比例为 3:1
        output_tokens = int(total_tokens * 0.25)
        total_output_cost = (output_tokens / 1000000) * self.config.mode_b_output_price
        
        total_token_cost = total_input_cost + total_output_cost
        
        # 计算综合单价（元/百万token）
        if total_tokens > 0:
            avg_token_price = (total_token_cost / total_tokens) * 1000000
        else:
            avg_token_price = 0
        
        hourly_cost = total_token_cost / hours if hours > 0 else 0
        daily_cost = hourly_cost * 24
        
        return {
            "total_token_cost": total_token_cost,
            "avg_token_price": avg_token_price,
            "cache_hit_tokens": cache_hit_tokens,
            "cache_miss_tokens": cache_miss_tokens,
            "hourly_cost": hourly_cost,
            "daily_cost": daily_cost
        }
    
    def calculate_combined(self, hours: float, request_count: int, total_tokens: int) -> Dict[str, Any]:
        """
        综合计算两种模式
        
        Args:
            hours: 使用时长（小时）
            request_count: 请求次数
            total_tokens: 总 Token 量
            
        Returns:
            综合费用统计
        """
        mode_a = self.calculate_mode_a(hours, request_count)
        mode_b = self.calculate_mode_b(hours, total_tokens)
        
        total_combined_cost = mode_a["total_request_cost"] + mode_b["total_token_cost"]
        
        return {
            "mode_a": mode_a,
            "mode_b": mode_b,
            "total_combined_cost": total_combined_cost,
            "hourly_cost_combined": total_combined_cost / hours if hours > 0 else 0,
            "daily_cost_combined": (total_combined_cost / hours if hours > 0 else 0) * 24
        }
    
    def calculate_from_records(self, records: List[TokenUsageRecord]) -> Dict[str, Any]:
        """
        从 Token 使用记录计算费用
        
        Args:
            records: Token 使用记录列表
            
        Returns:
            费用统计
        """
        if not records:
            return {
                "mode_a": {"total_request_cost": 0, "hourly_cost": 0, "daily_cost": 0},
                "mode_b": {
                    "total_token_cost": 0, "avg_token_price": 0,
                    "cache_hit_tokens": 0, "cache_miss_tokens": 0,
                    "hourly_cost": 0, "daily_cost": 0
                },
                "total_combined_cost": 0,
                "hourly_cost_combined": 0,
                "daily_cost_combined": 0
            }
        
        # 计算时间范围
        times = [r.timestamp for r in records]
        start_time = min(times)
        end_time = max(times)
        hours = (end_time - start_time).total_seconds() / 3600
        if hours == 0:
            hours = 1  # 默认 1 小时
        
        total_tokens = sum(r.total_tokens for r in records)
        request_count = sum(r.request_count for r in records)
        
        return self.calculate_combined(hours, request_count, total_tokens)
    
    def get_daily_trends(self, records: List[TokenUsageRecord]) -> List[Dict]:
        """
        获取每日费用趋势
        
        Args:
            records: Token 使用记录列表
            
        Returns:
            每日费用趋势列表
        """
        # 按日期分组
        daily_data = {}
        for record in records:
            date = record.timestamp.date().isoformat()
            if date not in daily_data:
                daily_data[date] = []
            daily_data[date].append(record)
        
        # 计算每日费用
        trends = []
        for date, day_records in sorted(daily_data.items()):
            cost_result = self.calculate_from_records(day_records)
            trends.append({
                "date": date,
                "total_cost": cost_result["total_combined_cost"],
                "mode_a_cost": cost_result["mode_a"]["total_request_cost"],
                "mode_b_cost": cost_result["mode_b"]["total_token_cost"]
            })
        
        return trends
    
    def get_hourly_trends(self, records: List[TokenUsageRecord]) -> List[Dict]:
        """
        获取每小时费用趋势
        
        Args:
            records: Token 使用记录列表
            
        Returns:
            每小时费用趋势列表
        """
        # 按小时分组
        hourly_data = {}
        for record in records:
            hour_key = record.timestamp.strftime("%Y-%m-%d %H:00")
            if hour_key not in hourly_data:
                hourly_data[hour_key] = []
            hourly_data[hour_key].append(record)
        
        # 计算每小时费用
        trends = []
        for hour_key, hour_records in sorted(hourly_data.items()):
            cost_result = self.calculate_from_records(hour_records)
            trends.append({
                "hour": hour_key[-5:],  # 只取小时部分
                "total_cost": cost_result["total_combined_cost"],
                "mode_a_cost": cost_result["mode_a"]["total_request_cost"],
                "mode_b_cost": cost_result["mode_b"]["total_token_cost"]
            })
        
        return trends
