#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
测试脚本 - 模拟Token使用
"""
import sys
import os
from datetime import datetime

# 添加项目路径
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from src.core.storage import StorageManager
from src.core.monitor import TokenMonitor


def main():
    print("🧪 AI Token 监控 - 测试脚本")
    print("=" * 50)

    storage = StorageManager()
    monitor = TokenMonitor(storage)

    # 模拟一些使用记录
    print("\n📝 添加测试记录...")

    # OpenAI GPT-4
    monitor.record_usage(
        model="gpt-4",
        prompt_tokens=2048,
        completion_tokens=512,
        source="OpenAI"
    )

    # Ollama 本地模型
    monitor.record_usage(
        model="llama3:8b",
        prompt_tokens=1024,
        completion_tokens=256,
        source="Ollama"
    )

    # Trae
    monitor.record_usage(
        model="claude-3-opus",
        prompt_tokens=3072,
        completion_tokens=1024,
        source="Trae"
    )

    # 再来几个
    monitor.record_usage(
        model="gpt-3.5-turbo",
        prompt_tokens=512,
        completion_tokens=128,
        source="OpenAI"
    )

    monitor.record_usage(
        model="gpt-4-turbo",
        prompt_tokens=1536,
        completion_tokens=384,
        source="OpenAI"
    )

    print("✅ 测试记录添加完成！")

    # 显示统计
    print("\n📊 今日统计:")
    stats = storage.get_statistics("day")
    print(f"   Token 总量: {stats['total_tokens']:,}")
    print(f"   请求次数: {stats['request_count']:,}")
    print(f"   费用估算: ${stats['cost']:.4f}")

    print("\n📈 模型统计:")
    for model, data in stats['model_stats'].items():
        print(f"   {model}: {data['total_tokens']:,} tokens, ${data['cost']:.4f}")

    print("\n🎉 测试完成！现在运行主程序查看界面吧")
    print("   python src/main.py")


if __name__ == "__main__":
    main()
