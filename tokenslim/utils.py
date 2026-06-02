# -*- coding: utf-8 -*-
"""
工具函数模块

提供语言检测、内容类型检测、token估算等通用工具函数。
"""

import math
import re
from typing import Dict


def detect_language(text: str) -> str:
    """
    简单的语言检测

    基于Unicode范围和字符比例进行语言检测。

    Args:
        text: 待检测的文本

    Returns:
        检测到的语言代码：
        - "zh": 中文
        - "ja": 日文
        - "ko": 韩文
        - "en": 英文
        - "mixed": 混合语言
        - "unknown": 未知
    """
    if not text or not text.strip():
        return "unknown"

    total_chars = len(text)
    scores = {
        "zh": 0.0,
        "ja": 0.0,
        "ko": 0.0,
        "en": 0.0,
    }

    for char in text:
        code = ord(char)

        # 中文（排除日文假名和韩文范围）
        if 0x4E00 <= code <= 0x9FFF or 0x3400 <= code <= 0x4DBF:
            scores["zh"] += 1
        # 平假名（日文特有）
        elif 0x3040 <= code <= 0x309F:
            scores["ja"] += 2  # 加权，因为假名是日文独有
        # 片假名（日文特有）
        elif 0x30A0 <= code <= 0x30FF:
            scores["ja"] += 2
        # 韩文音节
        elif 0xAC00 <= code <= 0xD7AF:
            scores["ko"] += 2  # 加权
        # 韩文字母
        elif 0x1100 <= code <= 0x11FF:
            scores["ko"] += 2
        # 英文字母
        elif char.isalpha():
            scores["en"] += 1

    # 计算各语言占比
    detected = []
    for lang, score in scores.items():
        ratio = score / total_chars if total_chars > 0 else 0
        if ratio > 0.1:  # 至少10%的占比才认为存在该语言
            detected.append((lang, ratio))

    if not detected:
        return "unknown"

    if len(detected) == 1:
        return detected[0][0]

    # 多种语言
    return "mixed"


def detect_content_type(text: str) -> str:
    """
    检测文本内容类型

    Args:
        text: 待检测的文本

    Returns:
        内容类型：
        - "json": JSON格式
        - "code": 代码
        - "log": 日志
        - "markdown": Markdown格式
        - "plain": 纯文本
    """
    if not text or not text.strip():
        return "plain"

    stripped = text.strip()

    # JSON检测
    if (stripped.startswith("{") and stripped.endswith("}")) or \
       (stripped.startswith("[") and stripped.endswith("]")):
        try:
            import json
            json.loads(stripped)
            return "json"
        except (json.JSONDecodeError, ValueError):
            pass

    # Markdown检测
    md_indicators = [
        r"^#{1,6}\s+",       # 标题
        r"^\*\s+",            # 无序列表
        r"^\d+\.\s+",         # 有序列表
        r"```",               # 代码块
        r"\[.+\]\(.+\)",      # 链接
        r"^\|.+\|",           # 表格
    ]
    md_count = 0
    sample_lines = stripped.split("\n")[:20]
    for line in sample_lines:
        for pattern in md_indicators:
            if re.match(pattern, line.strip()):
                md_count += 1
                break
    if md_count >= 2:
        return "markdown"

    # 日志检测
    log_patterns = [
        r"\d{4}-\d{2}-\d{2}",          # 日期
        r"\d{2}:\d{2}:\d{2}",          # 时间
        r"\[(DEBUG|INFO|WARN|ERROR|FATAL|CRITICAL|TRACE)\]",  # 日志级别
        r"^\w+\.\w+\s*:\s*",           # 模块名
    ]
    log_count = 0
    sample_lines = stripped.split("\n")[:10]
    for line in sample_lines:
        for pattern in log_patterns:
            if re.search(pattern, line):
                log_count += 1
                break
    if log_count >= 3:
        return "log"

    # 代码检测
    code_indicators = [
        r"^\s*(def |class |import |from |return )",     # Python
        r"^\s*(function |const |let |var |=> )",         # JS/TS
        r"^\s*(public |private |protected |void )",      # Java/C#
        r"^\s*(#include |int main|std::)",               # C/C++
        r"^\s*(fn |let mut |impl |pub )",                 # Rust
        r"^\s*(package |func |type )",                     # Go
        r"^\s*@\w+",                                       # 装饰器/注解
    ]
    code_count = 0
    sample_lines = stripped.split("\n")[:20]
    for line in sample_lines:
        for pattern in code_indicators:
            if re.match(pattern, line):
                code_count += 1
                break
    if code_count >= 2:
        return "code"

    return "plain"


def estimate_token_count(text: str) -> int:
    """
    基于字符数的粗略token估算

    估算规则：
    - 英文：平均4个字符约1个token
    - 中文/CJK：平均1.5个字符约1个token
    - 数字：平均3个字符约1个token
    - 标点：约1个字符1个token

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

    for char in text:
        code = ord(char)

        if _is_cjk_char(code):
            cjk_count += 1
        elif char.isalpha():
            latin_count += 1
        elif char.isdigit():
            digit_count += 1
        elif not char.isspace():
            punct_count += 1

    cjk_tokens = math.ceil(cjk_count / 1.5)
    latin_tokens = math.ceil(latin_count / 4)
    digit_tokens = math.ceil(digit_count / 3)

    return cjk_tokens + latin_tokens + digit_tokens + punct_tokens


def format_stats(stats: Dict) -> str:
    """
    格式化压缩统计信息为可读字符串

    Args:
        stats: 由CompressionEvaluator.evaluate()返回的统计字典

    Returns:
        格式化的统计信息字符串
    """
    lines = [
        "=" * 50,
        "TokenSlim 压缩统计",
        "=" * 50,
        f"原始长度:     {stats.get('original_length', 0)} 字符",
        f"压缩后长度:   {stats.get('compressed_length', 0)} 字符",
        f"压缩率:       {stats.get('compression_ratio', 0):.1f}%",
        f"原始Token:    ~{stats.get('original_tokens', 0)}",
        f"压缩后Token:  ~{stats.get('compressed_tokens', 0)}",
        f"Token节省:    ~{stats.get('estimated_token_savings', 0)}",
        f"语义保留度:   {stats.get('semantic_preservation_score', 0):.1%}",
        f"结构保留度:   {stats.get('structure_preservation', 0):.1%}",
        "=" * 50,
    ]
    return "\n".join(lines)


def _is_cjk_char(code: int) -> bool:
    """判断Unicode码点是否为CJK字符"""
    return (
        (0x4E00 <= code <= 0x9FFF)    # CJK统一汉字
        or (0x3400 <= code <= 0x4DBF)   # CJK扩展A
        or (0xF900 <= code <= 0xFAFF)   # CJK兼容汉字
        or (0x3040 <= code <= 0x309F)   # 平假名
        or (0x30A0 <= code <= 0x30FF)   # 片假名
        or (0xAC00 <= code <= 0xD7AF)   # 韩文音节
    )
