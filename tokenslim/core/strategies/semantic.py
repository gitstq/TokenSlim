# -*- coding: utf-8 -*-
"""
语义压缩策略

通过移除填充词、压缩冗余表达、合并重复内容来减少token数量，
同时尽可能保留关键语义信息。
"""

import re
from typing import List, Tuple

from tokenslim.core.strategies.base import CompressionStrategy


class SemanticStrategy(CompressionStrategy):
    """
    语义压缩策略

    功能：
    - 移除填充词（"in order to" -> "to"）
    - 压缩冗余表达（"very very" -> "very"）
    - 合并重复句子/段落
    - 压缩过度解释性文字
    - 保留关键信息标记（数字、专有名词、技术术语）
    """

    # 冗余短语映射表：冗余表达 -> 简洁表达
    REDUNDANT_PHRASES: List[Tuple[str, str]] = [
        # 冗余介词短语
        ("in order to", "to"),
        ("in order for", "for"),
        ("for the purpose of", "for"),
        ("with regard to", "about"),
        ("with respect to", "about"),
        ("in the event that", "if"),
        ("in the case that", "if"),
        ("in the event of", "on"),
        ("as a matter of fact", "in fact"),
        ("at this point in time", "now"),
        ("at the present time", "now"),
        ("at the end of the day", "ultimately"),
        ("for all intents and purposes", "essentially"),
        ("in light of the fact that", "since"),
        ("due to the fact that", "because"),
        ("owing to the fact that", "because"),
        ("on account of the fact that", "because"),
        ("it is important to note that", ""),
        ("it should be noted that", ""),
        ("it is worth mentioning that", ""),
        ("it is essential to note that", ""),
        ("it is crucial to note that", ""),
        ("it is evident that", ""),
        ("it is clear that", ""),
        ("it is obvious that", ""),
        ("it goes without saying that", ""),
        ("needless to say", ""),
        ("it is generally the case that", ""),
        ("it is well known that", ""),
        ("as is well known", ""),
        ("it has been observed that", ""),
        ("it can be seen that", ""),
        ("it can be observed that", ""),
        ("it is interesting to note that", ""),
        ("it is worth pointing out that", ""),
        ("it must be emphasized that", ""),
        ("it should be emphasized that", ""),
        ("it should be pointed out that", ""),
        ("it is worth noting that", ""),
        ("it is apparent that", ""),
        ("it is self-evident that", ""),
        ("it is understood that", ""),
        ("it is generally understood that", ""),
        # 冗余修饰
        ("absolutely essential", "essential"),
        ("absolutely necessary", "necessary"),
        ("completely finish", "finish"),
        ("completely eliminate", "eliminate"),
        ("end result", "result"),
        ("final outcome", "outcome"),
        ("free gift", "gift"),
        ("future plans", "plans"),
        ("past history", "history"),
        ("basic fundamentals", "fundamentals"),
        ("advance planning", "planning"),
        ("added bonus", "bonus"),
        ("close proximity", "proximity"),
        ("exact same", "same"),
        ("general consensus", "consensus"),
        ("join together", "join"),
        ("mutual cooperation", "cooperation"),
        ("revert back", "revert"),
        ("sum total", "total"),
        ("unexpected surprise", "surprise"),
        ("repeat again", "repeat"),
        ("brief summary", "summary"),
        ("new innovation", "innovation"),
    ]

    # 需要移除的填充词模式
    FILLER_PATTERNS: List[Tuple[str, str]] = [
        (r"\bvery\s+very\b", "very"),
        (r"\breally\s+really\b", "really"),
        (r"\bvery\s+much\b", ""),
        (r"\bbasically\b\s*,?\s*", ""),
        (r"\bliterally\b\s*,?\s*", ""),
        (r"\bactually\b\s*,?\s*", ""),
        (r"\bhonestly\b\s*,?\s*", ""),
        (r"\bsimply\b\s*,?\s*", ""),
        (r"\bjust\b\s+", " "),
        (r"\bthat\s+is\s+to\s+say\b\s*,?\s*", "i.e. "),
        (r"\bin\s+other\s+words\b\s*,?\s*", ""),
    ]

    @property
    def name(self) -> str:
        return "semantic"

    @property
    def description(self) -> str:
        return "语义压缩：移除填充词、压缩冗余表达、合并重复内容"

    def compress(self, text: str) -> str:
        """执行语义压缩"""
        if not text:
            return text

        result = text

        # 1. 替换冗余短语
        result = self._replace_redundant_phrases(result)

        # 2. 移除填充词模式
        result = self._remove_filler_patterns(result)

        # 3. 合并重复句子
        result = self._merge_repeated_sentences(result)

        # 4. 清理多余空白
        result = self._cleanup_whitespace(result)

        return result.strip()

    def estimate_savings(self, text: str) -> float:
        """预估语义压缩的节省百分比"""
        if not text:
            return 0.0

        original_len = len(text)
        compressed_len = len(self.compress(text))

        if original_len == 0:
            return 0.0

        return round((1 - compressed_len / original_len) * 100, 2)

    def _replace_redundant_phrases(self, text: str) -> str:
        """替换冗余短语为简洁表达"""
        result = text
        # 按短语长度降序排列，优先匹配更长的短语
        sorted_phrases = sorted(
            self.REDUNDANT_PHRASES, key=lambda x: len(x[0]), reverse=True
        )
        for redundant, concise in sorted_phrases:
            # 使用不区分大小写的替换
            pattern = re.compile(re.escape(redundant), re.IGNORECASE)
            replacement = concise if concise else ""
            result = pattern.sub(replacement, result)
        return result

    def _remove_filler_patterns(self, text: str) -> str:
        """移除填充词模式"""
        result = text
        for pattern, replacement in self.FILLER_PATTERNS:
            result = re.sub(pattern, replacement, result, flags=re.IGNORECASE)
        return result

    def _merge_repeated_sentences(self, text: str) -> str:
        """合并重复或高度相似的连续句子"""
        sentences = re.split(r"(?<=[.!?])\s+", text)
        if len(sentences) <= 1:
            return text

        unique_sentences = []
        seen_normalized = set()

        for sentence in sentences:
            # 标准化：转小写、去除首尾空白
            normalized = sentence.strip().lower()
            if not normalized:
                continue

            if normalized not in seen_normalized:
                seen_normalized.add(normalized)
                unique_sentences.append(sentence.strip())

        return " ".join(unique_sentences)

    def _cleanup_whitespace(self, text: str) -> str:
        """清理替换后产生的多余空白"""
        # 压缩连续空格
        result = re.sub(r"  +", " ", text)
        # 移除句首多余空格
        result = re.sub(r"\.\s+\.", ". ", result)
        # 移除逗号前空格
        result = re.sub(r"\s+,", ",", result)
        # 移除句号前空格
        result = re.sub(r"\s+\.", ".", result)
        return result
