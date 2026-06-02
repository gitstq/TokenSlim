# -*- coding: utf-8 -*-
"""
空白/格式压缩策略

通过移除多余的空白字符、空行、缩进等来减少token数量。
保留文本的基本结构和可读性。
"""

import re

from tokenslim.core.strategies.base import CompressionStrategy


class WhitespaceStrategy(CompressionStrategy):
    """
    空白压缩策略

    功能：
    - 移除多余空行（保留最多1个）
    - 压缩连续空格为单个
    - 移除行首行尾空白
    - 压缩缩进（保留结构但减少层级）
    - 移除注释中的冗余空白
    """

    @property
    def name(self) -> str:
        return "whitespace"

    @property
    def description(self) -> str:
        return "空白/格式压缩：移除多余空白字符、空行和缩进"

    def compress(self, text: str) -> str:
        """执行空白压缩"""
        if not text:
            return text

        result = text

        # 1. 移除行首行尾空白
        result = self._strip_lines(result)

        # 2. 压缩连续空行（保留最多1个空行）
        result = self._collapse_blank_lines(result)

        # 3. 压缩行内连续空格为单个
        result = self._collapse_spaces(result)

        # 4. 压缩缩进（将缩进层级减半，最少保留1级）
        result = self._compress_indentation(result)

        # 5. 移除行尾多余空白
        result = self._strip_trailing_whitespace(result)

        return result.strip()

    def estimate_savings(self, text: str) -> float:
        """预估空白压缩的节省百分比"""
        if not text:
            return 0.0

        original_len = len(text)
        compressed_len = len(self.compress(text))

        if original_len == 0:
            return 0.0

        return round((1 - compressed_len / original_len) * 100, 2)

    def _strip_lines(self, text: str) -> str:
        """移除每行首尾的空白字符"""
        lines = text.split("\n")
        return "\n".join(line.strip() for line in lines)

    def _collapse_blank_lines(self, text: str) -> str:
        """将连续的空行压缩为最多一个空行"""
        # 将两个及以上连续空行替换为一个
        return re.sub(r"\n{3,}", "\n\n", text)

    def _collapse_spaces(self, text: str) -> str:
        """将行内连续空格压缩为单个空格"""
        lines = text.split("\n")
        compressed = []
        for line in lines:
            # 压缩连续空格（但保留行首缩进）
            compressed.append(re.sub(r"(?<=\S)  +", " ", line))
        return "\n".join(compressed)

    def _compress_indentation(self, text: str) -> str:
        """压缩缩进：将缩进减半，最少保留1个空格"""
        lines = text.split("\n")
        compressed = []

        for line in lines:
            # 计算行首空格数
            leading_spaces = len(line) - len(line.lstrip(" "))
            if leading_spaces > 2:
                # 将缩进减半，最少保留2个空格
                new_indent = max(2, leading_spaces // 2)
                compressed.append(" " * new_indent + line.lstrip(" "))
            else:
                compressed.append(line)

        return "\n".join(compressed)

    def _strip_trailing_whitespace(self, text: str) -> str:
        """移除每行末尾的空白字符"""
        lines = text.split("\n")
        return "\n".join(line.rstrip() for line in lines)
