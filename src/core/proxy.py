#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Mitmproxy拦截插件
用于拦截OpenAI兼容API请求并统计Token用量
"""
import json
from mitmproxy import http, ctx
import sys
import os

# 添加项目路径
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from core.storage import StorageManager
from core.monitor import TokenMonitor


class TokenInterceptor:
    """Token用量拦截器"""

    def __init__(self):
        self.storage = StorageManager()
        self.monitor = TokenMonitor(self.storage)
        ctx.log.info("AI Token用量监控拦截器已启动")

    def response(self, flow: http.HTTPFlow):
        """处理响应"""
        try:
            # 检查是否为OpenAI兼容接口
            if self._is_openai_compatible(flow):
                self._process_openai_response(flow)
        except Exception as e:
            ctx.log.error(f"处理响应失败: {e}")

    def _is_openai_compatible(self, flow: http.HTTPFlow) -> bool:
        """判断是否为OpenAI兼容接口"""
        host = flow.request.host.lower()
        path = flow.request.path.lower()

        # OpenAI官方
        if "api.openai.com" in host and "/v1/chat/completions" in path:
            return True
        # Ollama
        if ("localhost" in host or "127.0.0.1" in host) and "ollama" in path:
            return True
        # Trae/OpenCode等其他API
        if "trae" in host or "opencode" in host:
            return True
        # 其他兼容接口
        if "/chat/completions" in path:
            return True

        return False

    def _process_openai_response(self, flow: http.HTTPFlow):
        """处理OpenAI兼容响应"""
        try:
            request_body = flow.request.text
            response_body = flow.response.text

            if not response_body:
                return

            # 解析响应
            response_data = json.loads(response_body)

            # 获取模型
            model = response_data.get("model", "unknown")

            # 获取Token用量
            usage = response_data.get("usage", {})
            prompt_tokens = usage.get("prompt_tokens", 0)
            completion_tokens = usage.get("completion_tokens", 0)

            if prompt_tokens == 0 and completion_tokens == 0:
                # 尝试从请求中估算
                if request_body:
                    request_data = json.loads(request_body)
                    messages = request_data.get("messages", [])
                    prompt_text = " ".join([m.get("content", "") for m in messages])
                    prompt_tokens = len(prompt_text) // 4  # 粗略估算
                return

            # 确定来源
            host = flow.request.host
            if "openai.com" in host:
                source = "OpenAI"
            elif "ollama" in host or "localhost" in host:
                source = "Ollama"
            elif "trae" in host:
                source = "Trae"
            elif "opencode" in host:
                source = "OpenCode"
            else:
                source = "Custom"

            # 记录用量
            self.monitor.record_usage(
                model=model,
                prompt_tokens=prompt_tokens,
                completion_tokens=completion_tokens,
                source=source,
                endpoint=f"{flow.request.host}{flow.request.path}"
            )

            ctx.log.info(f"已记录Token用量: {model} - {prompt_tokens}/{completion_tokens} ({source})")

        except Exception as e:
            ctx.log.error(f"解析OpenAI响应失败: {e}")


addons = [TokenInterceptor()]
