# -*- coding: utf-8 -*-
"""
TokenSlim 核心压缩引擎

提供统一的压缩接口，支持多种压缩策略和自动文本类型检测。
"""

import os
from typing import Dict, List, Optional

from tokenslim.config import DEFAULT_CONFIG, load_config
from tokenslim.core.evaluator import CompressionEvaluator
from tokenslim.core.strategies.base import CompressionStrategy
from tokenslim.core.strategies.multilingual import MultilingualStrategy
from tokenslim.core.strategies.semantic import SemanticStrategy
from tokenslim.core.strategies.structural import StructuralStrategy
from tokenslim.core.strategies.whitespace import WhitespaceStrategy
from tokenslim.utils import detect_content_type, estimate_token_count


class TokenSlim:
    """
    TokenSlim 主压缩器类

    支持多种压缩策略，可自动检测文本类型并选择最优策略组合。

    用法示例::

        from tokenslim import TokenSlim

        compressor = TokenSlim()
        result = compressor.compress("your text here")
        stats = compressor.get_stats("your text here", result)
    """

    # 策略注册表
    STRATEGY_MAP = {
        "whitespace": WhitespaceStrategy,
        "semantic": SemanticStrategy,
        "structural": StructuralStrategy,
        "multilingual": MultilingualStrategy,
    }

    def __init__(
        self,
        strategies: Optional[List[str]] = None,
        config: Optional[Dict] = None,
    ):
        """
        初始化压缩器

        Args:
            strategies: 启用的策略名称列表，None表示使用默认配置
            config: 自定义配置字典，None表示使用默认配置
        """
        self._config = config or DEFAULT_CONFIG

        # 初始化评估器
        self._evaluator = CompressionEvaluator()

        # 初始化策略
        if strategies is None:
            strategies = self._config.get("enabled_strategies", [
                "whitespace", "semantic", "structural", "multilingual"
            ])

        self._strategies: Dict[str, CompressionStrategy] = {}
        for name in strategies:
            if name in self.STRATEGY_MAP:
                self._strategies[name] = self.STRATEGY_MAP[name]()

    @property
    def strategies(self) -> Dict[str, CompressionStrategy]:
        """获取当前启用的策略字典"""
        return self._strategies

    def compress(self, text: str, strategy: str = "auto") -> str:
        """
        主压缩方法

        Args:
            text: 待压缩的原始文本
            strategy: 压缩策略名称，支持以下选项：
                - "auto": 自动检测文本类型并选择最优策略组合（默认）
                - "whitespace": 纯空白压缩
                - "semantic": 语义压缩
                - "structural": 结构压缩
                - "aggressive": 激进压缩（所有策略组合）

        Returns:
            压缩后的文本
        """
        if not text or not text.strip():
            return ""

        if strategy == "auto":
            return self._auto_compress(text)
        elif strategy == "aggressive":
            return self._aggressive_compress(text)
        elif strategy in self._strategies:
            return self._strategies[strategy].compress(text)
        else:
            raise ValueError(
                f"未知策略: '{strategy}'。"
                f"可用策略: {list(self._strategies.keys())}, auto, aggressive"
            )

    def compress_file(self, filepath: str, strategy: str = "auto") -> str:
        """
        压缩文件内容

        Args:
            filepath: 文件路径
            strategy: 压缩策略名称

        Returns:
            压缩后的文本

        Raises:
            FileNotFoundError: 文件不存在
            IOError: 文件读取错误
        """
        if not os.path.exists(filepath):
            raise FileNotFoundError(f"文件不存在: {filepath}")

        # 尝试多种编码
        encodings = ["utf-8", "gbk", "gb2312", "latin-1"]
        content = None

        for encoding in encodings:
            try:
                with open(filepath, "r", encoding=encoding) as f:
                    content = f.read()
                break
            except (UnicodeDecodeError, LookupError):
                continue

        if content is None:
            raise IOError(f"无法读取文件: {filepath}（编码不支持）")

        return self.compress(content, strategy)

    def batch_compress(
        self, texts: List[str], strategy: str = "auto"
    ) -> List[str]:
        """
        批量压缩文本

        Args:
            texts: 待压缩的文本列表
            strategy: 压缩策略名称

        Returns:
            压缩后的文本列表
        """
        return [self.compress(text, strategy) for text in texts]

    def get_stats(self, original: str, compressed: str) -> Dict:
        """
        返回压缩统计信息

        Args:
            original: 原始文本
            compressed: 压缩后的文本

        Returns:
            包含压缩统计信息的字典
        """
        return self._evaluator.evaluate(original, compressed)

    def _auto_compress(self, text: str) -> str:
        """
        自动压缩：检测文本类型并选择最优策略组合

        策略选择逻辑：
        1. 检测内容类型（JSON/代码/日志/Markdown/纯文本）
        2. 检测语言
        3. 根据检测结果组合最优策略
        """
        result = text
        content_type = detect_content_type(text)

        # 所有文本都先进行空白压缩
        if "whitespace" in self._strategies:
            result = self._strategies["whitespace"].compress(result)

        # 根据内容类型选择策略
        if content_type in ("json", "code", "log", "markdown"):
            # 结构化内容：使用结构压缩
            if "structural" in self._strategies:
                result = self._strategies["structural"].compress(result)
        else:
            # 非结构化内容：使用语义压缩
            if "semantic" in self._strategies:
                result = self._strategies["semantic"].compress(result)

        # 多语言优化（如果检测到CJK字符）
        if "multilingual" in self._strategies:
            cjk_count = self._count_cjk_chars(result)
            if cjk_count > 0:
                result = self._strategies["multilingual"].compress(result)

        return result

    def _aggressive_compress(self, text: str) -> str:
        """
        激进压缩：应用所有可用策略

        按顺序应用：空白 -> 语义 -> 结构 -> 多语言
        """
        result = text

        # 策略执行顺序
        strategy_order = [
            "whitespace",
            "semantic",
            "structural",
            "multilingual",
        ]

        for name in strategy_order:
            if name in self._strategies:
                result = self._strategies[name].compress(result)

        return result

    @staticmethod
    def _count_cjk_chars(text: str) -> int:
        """统计文本中的CJK字符数量"""
        count = 0
        for char in text:
            code = ord(char)
            if (
                (0x4E00 <= code <= 0x9FFF)
                or (0x3400 <= code <= 0x4DBF)
                or (0xF900 <= code <= 0xFAFF)
                or (0x3040 <= code <= 0x309F)
                or (0x30A0 <= code <= 0x30FF)
                or (0xAC00 <= code <= 0xD7AF)
            ):
                count += 1
        return count
