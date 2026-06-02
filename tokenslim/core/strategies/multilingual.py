# -*- coding: utf-8 -*-
"""
多语言优化策略

针对中日韩等语言的token特性进行特殊优化，
包括标点符号压缩、全角空格处理、助词优化等。
"""

import re
from typing import Dict, List, Tuple

from tokenslim.core.strategies.base import CompressionStrategy


class MultilingualStrategy(CompressionStrategy):
    """
    多语言优化策略

    功能：
    - 中文: 合并重复标点符号，压缩全角空格
    - 日文: 优化假名序列，压缩重复助词
    - 韩文: 压缩重复助词和语尾
    - 混合文本: 优化不同语言间的空白
    """

    # Unicode范围定义
    CJK_RANGES = {
        "chinese": [
            (0x4E00, 0x9FFF),    # CJK统一汉字
            (0x3400, 0x4DBF),    # CJK扩展A
            (0x20000, 0x2A6DF),  # CJK扩展B
            (0xF900, 0xFAFF),    # CJK兼容汉字
        ],
        "japanese": [
            (0x3040, 0x309F),    # 平假名
            (0x30A0, 0x30FF),    # 片假名
        ],
        "korean": [
            (0xAC00, 0xD7AF),    # 韩文音节
            (0x1100, 0x11FF),    # 韩文字母
        ],
    }

    # 中文重复标点压缩映射
    CHINESE_PUNCTUATION_MAP = {
        "！！": "！",
        "？？": "？",
        "。。": "。",
        "，，": "，",
        "……": "…",
        "——": "—",
    }

    # 日文重复助词
    JAPANESE_PARTICLES = [
        "はは",  # 重复助词"は"
        "がが",  # 重复助词"が"
        "をを",  # 重复助词"を"
        "にに",  # 重复助词"に"
        "ので",  # 冗余助词组合
    ]

    # 韩文重复助词/语尾
    KOREAN_PARTICLES = [
        "은은",  # 重复助词
        "는는",  # 重复助词
        "이이",  # 重复助词
        "가가",  # 重复助词
    ]

    @property
    def name(self) -> str:
        return "multilingual"

    @property
    def description(self) -> str:
        return "多语言优化：中日韩token特殊处理"

    def compress(self, text: str) -> str:
        """执行多语言优化压缩"""
        if not text:
            return text

        result = text

        # 1. 检测文本中包含的语言
        languages = self._detect_languages(text)

        # 2. 根据检测到的语言应用对应优化
        if "chinese" in languages:
            result = self._optimize_chinese(result)
        if "japanese" in languages:
            result = self._optimize_japanese(result)
        if "korean" in languages:
            result = self._optimize_korean(result)

        # 3. 优化混合语言间的空白
        if len(languages) > 1:
            result = self._optimize_mixed_whitespace(result)

        # 4. 压缩全角空格
        result = self._compress_fullwidth_spaces(result)

        return result

    def estimate_savings(self, text: str) -> float:
        """预估多语言优化的节省百分比"""
        if not text:
            return 0.0

        original_len = len(text)
        compressed_len = len(self.compress(text))

        if original_len == 0:
            return 0.0

        return round((1 - compressed_len / original_len) * 100, 2)

    def _detect_languages(self, text: str) -> List[str]:
        """
        检测文本中包含的语言

        Returns:
            检测到的语言列表，如 ["chinese", "english"]
        """
        languages = set()

        for char in text:
            code = ord(char)

            # 检查中文
            for start, end in self.CJK_RANGES["chinese"]:
                if start <= code <= end:
                    languages.add("chinese")
                    break

            # 检查日文
            for start, end in self.CJK_RANGES["japanese"]:
                if start <= code <= end:
                    languages.add("japanese")
                    break

            # 检查韩文
            for start, end in self.CJK_RANGES["korean"]:
                if start <= code <= end:
                    languages.add("korean")
                    break

        # 检测英文
        if re.search(r"[a-zA-Z]{3,}", text):
            languages.add("english")

        return list(languages)

    def _optimize_chinese(self, text: str) -> str:
        """优化中文文本"""
        result = text

        # 合并重复的中文标点符号
        for repeated, single in self.CHINESE_PUNCTUATION_MAP.items():
            result = result.replace(repeated, single)

        # 进一步压缩：3个及以上相同标点合并为1个
        result = re.sub(r"([！？。，、；：])\1{2,}", r"\1", result)

        # 压缩中文引号内的多余空白
        result = re.sub(r"\u3000+", "\u3000", result)  # 全角空格

        return result

    def _optimize_japanese(self, text: str) -> str:
        """优化日文文本"""
        result = text

        # 压缩重复助词
        for particle in self.JAPANESE_PARTICLES:
            result = result.replace(particle, particle[0])

        # 压缩连续的句号「。」
        result = re.sub(r"。{2,}", "。", result)

        # 压缩连续的逗号「、」
        result = re.sub(r"、{2,}", "、", result)

        return result

    def _optimize_korean(self, text: str) -> str:
        """优化韩文文本"""
        result = text

        # 压缩重复助词
        for particle in self.KOREAN_PARTICLES:
            result = result.replace(particle, particle[0])

        # 压缩连续的句号
        result = re.sub(r"\.{2,}", ".", result)

        return result

    def _optimize_mixed_whitespace(self, text: str) -> str:
        """优化混合语言文本中不同语言间的空白"""
        # 中英文混合：压缩中英文之间的多余空格
        # 中文和英文之间保留一个空格即可
        result = re.sub(r"([\u4e00-\u9fff])\s{2,}([a-zA-Z])", r"\1 \2", text)
        result = re.sub(r"([a-zA-Z])\s{2,}([\u4e00-\u9fff])", r"\1 \2", result)

        # 日文和英文之间
        result = re.sub(r"([\u3040-\u30ff])\s{2,}([a-zA-Z])", r"\1 \2", result)
        result = re.sub(r"([a-zA-Z])\s{2,}([\u3040-\u30ff])", r"\1 \2", result)

        return result

    def _compress_fullwidth_spaces(self, text: str) -> str:
        """压缩全角空格"""
        # 将连续全角空格压缩为单个
        result = re.sub(r"\u3000{2,}", "\u3000", text)
        # 将全角空格+半角空格压缩为全角空格
        result = re.sub(r"\u3000 +", "\u3000", result)
        return result
