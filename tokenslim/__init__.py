# -*- coding: utf-8 -*-
"""
TokenSlim - 轻量级LLM Token智能压缩引擎

纯Python实现，零外部依赖，对LLM输入文本进行智能压缩，
减少60-95%的token数量，同时保留语义完整性。
"""

__version__ = "1.0.0"
__author__ = "TokenSlim"
__description__ = "轻量级LLM Token智能压缩引擎"

from tokenslim.core.compressor import TokenSlim
from tokenslim.core.evaluator import CompressionEvaluator
from tokenslim.config import DEFAULT_CONFIG

__all__ = [
    "TokenSlim",
    "CompressionEvaluator",
    "DEFAULT_CONFIG",
    "__version__",
]
