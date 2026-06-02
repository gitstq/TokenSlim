# -*- coding: utf-8 -*-
"""
TokenSlim 压缩策略模块
"""

from tokenslim.core.strategies.base import CompressionStrategy
from tokenslim.core.strategies.whitespace import WhitespaceStrategy
from tokenslim.core.strategies.semantic import SemanticStrategy
from tokenslim.core.strategies.structural import StructuralStrategy
from tokenslim.core.strategies.multilingual import MultilingualStrategy

__all__ = [
    "CompressionStrategy",
    "WhitespaceStrategy",
    "SemanticStrategy",
    "StructuralStrategy",
    "MultilingualStrategy",
]
