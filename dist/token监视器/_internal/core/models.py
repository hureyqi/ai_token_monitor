#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
数据模型定义
"""
from dataclasses import dataclass, field
from datetime import datetime
from typing import Dict, List, Optional
import uuid


@dataclass
class TokenUsageRecord:
    """Token使用记录"""
    id: str = field(default_factory=lambda: str(uuid.uuid4()))
    timestamp: datetime = field(default_factory=datetime.now)
    model: str = ""
    prompt_tokens: int = 0
    completion_tokens: int = 0
    total_tokens: int = 0
    request_count: int = 1
    source: str = ""  # 来源：OpenAI, Ollama, Trae, OpenCode等
    endpoint: str = ""  # API端点
    cost: float = 0.0  # 估算费用

    def to_dict(self) -> Dict:
        """转换为字典"""
        return {
            "id": self.id,
            "timestamp": self.timestamp.isoformat(),
            "model": self.model,
            "prompt_tokens": self.prompt_tokens,
            "completion_tokens": self.completion_tokens,
            "total_tokens": self.total_tokens,
            "request_count": self.request_count,
            "source": self.source,
            "endpoint": self.endpoint,
            "cost": self.cost
        }

    @classmethod
    def from_dict(cls, data: Dict) -> 'TokenUsageRecord':
        """从字典创建"""
        data = data.copy()
        data["timestamp"] = datetime.fromisoformat(data["timestamp"])
        return cls(**data)


@dataclass
class UsageLimit:
    """用量限额"""
    limit_type: str  # hourly, daily, monthly
    request_limit: Optional[int] = None
    token_limit: Optional[int] = None
    warning_threshold: float = 0.8  # 预警阈值，默认80%

    def to_dict(self) -> Dict:
        return {
            "limit_type": self.limit_type,
            "request_limit": self.request_limit,
            "token_limit": self.token_limit,
            "warning_threshold": self.warning_threshold
        }

    @classmethod
    def from_dict(cls, data: Dict) -> 'UsageLimit':
        return cls(**data)


@dataclass
class CostCalculatorConfig:
    """费用计算器配置"""
    # 模式A：按请求次数计费
    mode_a_request_price: float = 0.001  # 单次请求价格（元）
    
    # 模式B：按 Token 用量计费
    mode_b_cache_miss_price: float = 10.0  # 未命中缓存单价（元/百万token）
    mode_b_cache_hit_price: float = 2.0  # 命中缓存单价（元/百万token）
    mode_b_output_price: float = 30.0  # 输出 token 单价（元/百万token）
    mode_b_cache_hit_rate: float = 0.5  # 缓存命中率（0-1）
    
    # 当日花费报警
    daily_cost_limit: float = 100.0  # 当日花费上限（元）
    daily_cost_warning_threshold: float = 0.8  # 预警阈值（0-1）
    
    def to_dict(self) -> Dict:
        return {
            "mode_a_request_price": self.mode_a_request_price,
            "mode_b_cache_miss_price": self.mode_b_cache_miss_price,
            "mode_b_cache_hit_price": self.mode_b_cache_hit_price,
            "mode_b_output_price": self.mode_b_output_price,
            "mode_b_cache_hit_rate": self.mode_b_cache_hit_rate,
            "daily_cost_limit": self.daily_cost_limit,
            "daily_cost_warning_threshold": self.daily_cost_warning_threshold
        }
    
    @classmethod
    def from_dict(cls, data: Dict) -> 'CostCalculatorConfig':
        return cls(
            mode_a_request_price=data.get("mode_a_request_price", 0.001),
            mode_b_cache_miss_price=data.get("mode_b_cache_miss_price", 10.0),
            mode_b_cache_hit_price=data.get("mode_b_cache_hit_price", 2.0),
            mode_b_output_price=data.get("mode_b_output_price", 30.0),
            mode_b_cache_hit_rate=data.get("mode_b_cache_hit_rate", 0.5),
            daily_cost_limit=data.get("daily_cost_limit", 100.0),
            daily_cost_warning_threshold=data.get("daily_cost_warning_threshold", 0.8)
        )


@dataclass
class AppSettings:
    """应用设置"""
    dark_mode: bool = True
    auto_start: bool = False
    sound_enabled: bool = True
    limits: Dict[str, UsageLimit] = field(default_factory=dict)
    model_prices: Dict[str, Dict[str, float]] = field(default_factory=dict)
    cost_config: CostCalculatorConfig = field(default_factory=CostCalculatorConfig)

    def __post_init__(self):
        """初始化默认价格"""
        if not self.model_prices:
            self.model_prices = {
                "gpt-4": {"prompt": 0.03, "completion": 0.06},
                "gpt-4-turbo": {"prompt": 0.01, "completion": 0.03},
                "gpt-3.5-turbo": {"prompt": 0.001, "completion": 0.002},
                "claude-3-opus": {"prompt": 0.015, "completion": 0.075},
                "claude-3-sonnet": {"prompt": 0.003, "completion": 0.015},
                "default": {"prompt": 0.002, "completion": 0.004}
            }

    def to_dict(self) -> Dict:
        return {
            "dark_mode": self.dark_mode,
            "auto_start": self.auto_start,
            "sound_enabled": self.sound_enabled,
            "limits": {k: v.to_dict() for k, v in self.limits.items()},
            "model_prices": self.model_prices,
            "cost_config": self.cost_config.to_dict()
        }

    @classmethod
    def from_dict(cls, data: Dict) -> 'AppSettings':
        limits = {}
        if "limits" in data:
            limits = {k: UsageLimit.from_dict(v) for k, v in data["limits"].items()}
        
        cost_config = CostCalculatorConfig()
        if "cost_config" in data:
            cost_config = CostCalculatorConfig.from_dict(data["cost_config"])
        
        return cls(
            dark_mode=data.get("dark_mode", True),
            auto_start=data.get("auto_start", False),
            sound_enabled=data.get("sound_enabled", True),
            limits=limits,
            model_prices=data.get("model_prices", {}),
            cost_config=cost_config
        )
