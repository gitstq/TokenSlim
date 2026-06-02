# -*- coding: utf-8 -*-
"""
压缩质量评估器

评估压缩结果的质量，包括压缩率、token节省估算、
语义保留度评分和结构保留度。
"""

import math
import re
from typing import Dict, List


class CompressionEvaluator:
    """
    压缩质量评估器

    功能：
    - 计算压缩率
    - 预估token节省数（基于字符估算）
    - 评估语义保留度（基于关键词保留率）
    - 评估结构保留度
    """

    # 英文停用词（用于关键词提取时过滤）
    STOP_WORDS = {
        "a", "an", "the", "is", "are", "was", "were", "be", "been", "being",
        "have", "has", "had", "do", "does", "did", "will", "would", "could",
        "should", "may", "might", "shall", "can", "need", "dare", "ought",
        "used", "to", "of", "in", "for", "on", "with", "at", "by", "from",
        "as", "into", "through", "during", "before", "after", "above", "below",
        "between", "out", "off", "over", "under", "again", "further", "then",
        "once", "here", "there", "when", "where", "why", "how", "all", "each",
        "every", "both", "few", "more", "most", "other", "some", "such", "no",
        "nor", "not", "only", "own", "same", "so", "than", "too", "very",
        "just", "because", "but", "and", "or", "if", "while", "that", "this",
        "these", "those", "it", "its", "he", "she", "they", "them", "we",
        "you", "i", "me", "my", "your", "his", "her", "our", "their",
    }

    def evaluate(self, original: str, compressed: str) -> Dict:
        """
        全面评估压缩质量

        Args:
            original: 原始文本
            compressed: 压缩后的文本

        Returns:
            包含各项评估指标的字典
        """
        if not original:
            return {
                "compression_ratio": 0.0,
                "estimated_token_savings": 0,
                "semantic_preservation_score": 1.0,
                "structure_preservation": 1.0,
                "original_length": 0,
                "compressed_length": 0,
                "original_tokens": 0,
                "compressed_tokens": 0,
            }

        original_len = len(original)
        compressed_len = len(compressed)
        original_tokens = self.estimate_tokens(original)
        compressed_tokens = self.estimate_tokens(compressed)

        # 压缩率
        compression_ratio = round(
            (1 - compressed_len / original_len) * 100, 2
        ) if original_len > 0 else 0.0

        # 预估token节省数
        token_savings = original_tokens - compressed_tokens

        # 语义保留度评分
        semantic_score = self._calculate_semantic_score(original, compressed)

        # 结构保留度
        structure_score = self._calculate_structure_score(original, compressed)

        return {
            "compression_ratio": compression_ratio,
            "estimated_token_savings": token_savings,
            "semantic_preservation_score": semantic_score,
            "structure_preservation": structure_score,
            "original_length": original_len,
            "compressed_length": compressed_len,
            "original_tokens": original_tokens,
            "compressed_tokens": compressed_tokens,
        }

    def keyword_overlap(self, original: str, compressed: str) -> float:
        """
        计算原文和压缩文本的关键词重叠率

        Args:
            original: 原始文本
            compressed: 压缩后的文本

        Returns:
            关键词重叠率，范围 0.0 ~ 1.0
        """
        original_keywords = self._extract_keywords(original)
        compressed_keywords = self._extract_keywords(compressed)

        if not original_keywords:
            return 1.0

        # 计算交集
        overlap = set(original_keywords) & set(compressed_keywords)
        return len(overlap) / len(original_keywords)

    def estimate_tokens(self, text: str) -> int:
        """
        基于字符数的粗略token估算

        估算规则：
        - 英文：平均4个字符约1个token
        - 中文/CJK：平均1.5个字符约1个token
        - 数字和标点：约1个字符1个token
        - 混合文本：加权估算

        Args:
            text: 待估算的文本

        Returns:
            预估的token数量
        """
        if not text:
            return 0

        cjk_count = 0
        latin_count = 0
        digit_count = 0
        punct_count = 0
        other_count = 0

        for char in text:
            code = ord(char)

            if self._is_cjk(code):
                cjk_count += 1
            elif char.isalpha():
                latin_count += 1
            elif char.isdigit():
                digit_count += 1
            elif char in " \t\n\r":
                # 空白字符通常不单独计为token
                other_count += 1
            else:
                punct_count += 1

        # 各类字符的token估算
        cjk_tokens = math.ceil(cjk_count / 1.5)
        latin_tokens = math.ceil(latin_count / 4)
        digit_tokens = math.ceil(digit_count / 3)
        punct_tokens = punct_count

        return cjk_tokens + latin_tokens + digit_tokens + punct_tokens

    def _extract_keywords(self, text: str) -> List[str]:
        """
        从文本中提取关键词

        提取规则：
        - 英文：提取长度>=3的单词，过滤停用词
        - 数字：保留
        - CJK字符：保留所有汉字
        - 技术术语：保留驼峰和下划线命名

        Args:
            text: 输入文本

        Returns:
            关键词列表
        """
        keywords = []

        # 提取英文单词
        english_words = re.findall(r"[a-zA-Z][a-zA-Z0-9]*", text)
        for word in english_words:
            lower = word.lower()
            if len(lower) >= 3 and lower not in self.STOP_WORDS:
                keywords.append(lower)

        # 提取数字（含单位）
        numbers = re.findall(r"\d+\.?\d*\s*[a-zA-Z%]*", text)
        keywords.extend(numbers)

        # 提取CJK字符（每个汉字作为独立关键词）
        cjk_chars = re.findall(r"[\u4e00-\u9fff]", text)
        keywords.extend(cjk_chars)

        # 提取技术标识符（驼峰、下划线命名）
        identifiers = re.findall(
            r"(?:[a-z]+(?:_[a-z]+)+|(?:[A-Z][a-z]*)+)", text
        )
        for ident in identifiers:
            keywords.append(ident)

        return keywords

    def _calculate_semantic_score(self, original: str, compressed: str) -> float:
        """
        计算语义保留度评分

        基于以下因素综合评分：
        - 关键词保留率（权重50%）
        - 数字保留率（权重20%）
        - 专有名词/技术术语保留率（权重30%）

        Args:
            original: 原始文本
            compressed: 压缩后的文本

        Returns:
            语义保留度评分，范围 0.0 ~ 1.0
        """
        # 关键词保留率
        kw_overlap = self.keyword_overlap(original, compressed)

        # 数字保留率
        original_numbers = set(re.findall(r"\d+\.?\d*", original))
        compressed_numbers = set(re.findall(r"\d+\.?\d*", compressed))
        number_ratio = (
            len(original_numbers & compressed_numbers) / len(original_numbers)
            if original_numbers
            else 1.0
        )

        # 技术术语保留率（驼峰命名、下划线命名）
        original_terms = set(
            re.findall(r"(?:[a-z]+(?:_[a-z]+)+|(?:[A-Z][a-z]*)+)", original)
        )
        compressed_terms = set(
            re.findall(r"(?:[a-z]+(?:_[a-z]+)+|(?:[A-Z][a-z]*)+)", compressed)
        )
        term_ratio = (
            len(original_terms & compressed_terms) / len(original_terms)
            if original_terms
            else 1.0
        )

        # 加权评分
        score = (
            kw_overlap * 0.5
            + number_ratio * 0.2
            + term_ratio * 0.3
        )

        return round(min(1.0, score), 4)

    def _calculate_structure_score(self, original: str, compressed: str) -> float:
        """
        计算结构保留度

        基于以下因素：
        - 段落数量保留率
        - 句子数量保留率
        - 列表/编号保留率

        Args:
            original: 原始文本
            compressed: 压缩后的文本

        Returns:
            结构保留度评分，范围 0.0 ~ 1.0
        """
        # 段落保留率
        original_paragraphs = [p for p in original.split("\n\n") if p.strip()]
        compressed_paragraphs = [p for p in compressed.split("\n\n") if p.strip()]
        para_ratio = (
            min(len(compressed_paragraphs), len(original_paragraphs))
            / len(original_paragraphs)
            if original_paragraphs
            else 1.0
        )

        # 句子保留率
        original_sentences = re.split(r"[.!?]+", original)
        original_sentences = [s.strip() for s in original_sentences if s.strip()]
        compressed_sentences = re.split(r"[.!?]+", compressed)
        compressed_sentences = [s.strip() for s in compressed_sentences if s.strip()]
        sent_ratio = (
            min(len(compressed_sentences), len(original_sentences))
            / len(original_sentences)
            if original_sentences
            else 1.0
        )

        # 列表项保留率
        original_list_items = re.findall(r"^\s*[-*]\s+|^\s*\d+\.\s+", original, re.MULTILINE)
        compressed_list_items = re.findall(r"^\s*[-*]\s+|^\s*\d+\.\s+", compressed, re.MULTILINE)
        list_ratio = (
            min(len(compressed_list_items), len(original_list_items))
            / len(original_list_items)
            if original_list_items
            else 1.0
        )

        # 加权评分
        score = para_ratio * 0.3 + sent_ratio * 0.4 + list_ratio * 0.3

        return round(min(1.0, score), 4)

    @staticmethod
    def _is_cjk(code: int) -> bool:
        """判断字符是否为CJK字符"""
        return (
            (0x4E00 <= code <= 0x9FFF)    # CJK统一汉字
            or (0x3400 <= code <= 0x4DBF)   # CJK扩展A
            or (0xF900 <= code <= 0xFAFF)   # CJK兼容汉字
            or (0x3040 <= code <= 0x309F)   # 平假名
            or (0x30A0 <= code <= 0x30FF)   # 片假名
            or (0xAC00 <= code <= 0xD7AF)   # 韩文音节
        )
