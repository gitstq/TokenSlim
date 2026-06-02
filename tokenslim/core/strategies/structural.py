# -*- coding: utf-8 -*-
"""
结构压缩策略

针对特定格式（JSON、代码、日志、Markdown）进行优化压缩，
移除格式冗余但保留结构信息。
"""

import json
import re
from typing import Optional

from tokenslim.core.strategies.base import CompressionStrategy


class StructuralStrategy(CompressionStrategy):
    """
    结构压缩策略

    功能：
    - JSON: 移除不必要的缩进和空白，压缩key名（可选）
    - 代码: 移除注释、空行，压缩缩进
    - 日志: 移除时间戳冗余部分、重复前缀
    - Markdown: 压缩格式标记但保留结构
    """

    @property
    def name(self) -> str:
        return "structural"

    @property
    def description(self) -> str:
        return "结构压缩：针对JSON/代码/日志/Markdown格式优化"

    def compress(self, text: str) -> str:
        """执行结构压缩，自动检测内容类型"""
        if not text:
            return text

        content_type = self._detect_content_type(text)

        if content_type == "json":
            return self._compress_json(text)
        elif content_type == "code":
            return self._compress_code(text)
        elif content_type == "log":
            return self._compress_log(text)
        elif content_type == "markdown":
            return self._compress_markdown(text)
        else:
            # 普通文本，执行基本的格式清理
            return self._compress_plain(text)

    def estimate_savings(self, text: str) -> float:
        """预估结构压缩的节省百分比"""
        if not text:
            return 0.0

        original_len = len(text)
        compressed_len = len(self.compress(text))

        if original_len == 0:
            return 0.0

        return round((1 - compressed_len / original_len) * 100, 2)

    def _detect_content_type(self, text: str) -> str:
        """
        检测文本内容类型

        Returns:
            "json", "code", "log", "markdown", "plain"
        """
        stripped = text.strip()

        # JSON检测
        if (stripped.startswith("{") and stripped.endswith("}")) or \
           (stripped.startswith("[") and stripped.endswith("]")):
            try:
                json.loads(stripped)
                return "json"
            except (json.JSONDecodeError, ValueError):
                pass

        # 代码检测（在Markdown之前，避免#注释被误判为标题）
        code_indicators = [
            r"^\s*(def |class |import |from |return )",     # Python
            r"^\s*(function |const |let |var |=> )",         # JS
            r"^\s*(public |private |protected |void )",      # Java/C#
            r"^\s*(#include |int main|std::)",               # C/C++
            r"^\s*(fn |let mut |impl )",                     # Rust
            r"^\s*(package |func |type )",                   # Go
            r"^\s*(use |mod |pub )",                         # Rust
            r"^\s*@\w+",                                       # 装饰器/注解
        ]
        code_count = 0
        for line in stripped.split("\n")[:20]:
            for pattern in code_indicators:
                if re.match(pattern, line):
                    code_count += 1
                    break
        if code_count >= 2:
            return "code"

        # Markdown检测（提高阈值，避免与代码注释混淆）
        md_indicators = [
            r"^#{1,6}\s+\S",     # 标题（#后必须有非空白内容）
            r"^\*\s+",            # 无序列表
            r"^\d+\.\s+",         # 有序列表
            r"```",               # 代码块
            r"\[.+\]\(.+\)",      # 链接
            r"^\|.+\|",           # 表格
        ]
        md_count = 0
        for line in stripped.split("\n")[:20]:
            for pattern in md_indicators:
                if re.match(pattern, line.strip()):
                    md_count += 1
                    break
        if md_count >= 3:
            return "markdown"

        # 日志检测
        log_patterns = [
            r"\d{4}-\d{2}-\d{2}",          # 日期格式
            r"\d{2}:\d{2}:\d{2}",          # 时间格式
            r"\[(DEBUG|INFO|WARN|ERROR)\]", # 日志级别
            r"\[(TRACE|FATAL|CRITICAL)\]",  # 更多日志级别
            r"^\w+\.\w+\s*:\s*",           # 模块名: 消息
        ]
        log_count = 0
        for line in stripped.split("\n")[:10]:
            for pattern in log_patterns:
                if re.search(pattern, line):
                    log_count += 1
                    break
        if log_count >= 3:
            return "log"

        return "plain"

    def _compress_json(self, text: str) -> str:
        """压缩JSON：移除多余空白，紧凑输出"""
        try:
            data = json.loads(text.strip())
            # 使用separators移除所有多余空白
            return json.dumps(data, separators=(",", ":"), ensure_ascii=False)
        except (json.JSONDecodeError, ValueError):
            return text

    def _compress_code(self, text: str) -> str:
        """压缩代码：移除注释和空行，压缩缩进"""
        lines = text.split("\n")
        compressed = []

        # 检测注释风格
        has_hash_comments = any(
            re.match(r"^\s*#", line) for line in lines[:10]
        )
        has_slash_comments = any(
            re.match(r"^\s*//", line) for line in lines[:10]
        )
        has_block_comments = "/*" in text or "*/" in text

        in_block_comment = False
        for line in lines:
            stripped = line.strip()

            # 跳过空行
            if not stripped:
                continue

            # 处理块注释
            if has_block_comments:
                if "/*" in stripped and "*/" not in stripped:
                    in_block_comment = True
                    continue
                if in_block_comment:
                    if "*/" in stripped:
                        in_block_comment = False
                    continue

            # 跳过单行注释
            if has_hash_comments and stripped.startswith("#"):
                continue
            if has_slash_comments and stripped.startswith("//"):
                continue

            # 压缩缩进
            leading = len(line) - len(line.lstrip())
            if leading > 4:
                new_indent = max(2, leading // 2)
                compressed.append(" " * new_indent + stripped)
            else:
                compressed.append(stripped)

        return "\n".join(compressed)

    def _compress_log(self, text: str) -> str:
        """压缩日志：移除冗余时间戳部分、重复前缀"""
        lines = text.split("\n")
        compressed = []

        # 提取公共前缀
        common_prefix = self._find_common_prefix(lines)

        for line in lines:
            if not line.strip():
                continue

            compressed_line = line

            # 移除公共前缀
            if common_prefix and compressed_line.startswith(common_prefix):
                compressed_line = compressed_line[len(common_prefix):]

            # 压缩时间戳（保留时:分:秒，去掉毫秒和日期）
            compressed_line = re.sub(
                r"\d{4}-\d{2}-\d{2}[T ]\d{2}:\d{2}:\d{2}[.\d]*",
                "",
                compressed_line
            )

            # 移除重复的日志级别标记
            compressed_line = re.sub(
                r"\[(DEBUG|INFO|WARN|WARNING|ERROR|FATAL|CRITICAL|TRACE)\]\s*",
                r"\1: ",
                compressed_line
            )

            compressed.append(compressed_line.strip())

        return "\n".join(compressed)

    def _compress_markdown(self, text: str) -> str:
        """压缩Markdown：保留结构但减少格式冗余"""
        lines = text.split("\n")
        compressed = []

        prev_blank = False
        for line in lines:
            stripped = line.strip()

            # 压缩连续空行为单个
            if not stripped:
                if not prev_blank:
                    compressed.append("")
                    prev_blank = True
                continue
            prev_blank = False

            # 压缩标题前后的空白
            if re.match(r"^#{1,6}\s+", stripped):
                compressed.append(stripped)
                continue

            # 压缩列表项
            if re.match(r"^(\*|-|\d+\.)\s+", stripped):
                compressed.append(stripped)
                continue

            # 移除行内多余空格
            compressed.append(re.sub(r"  +", " ", stripped))

        return "\n".join(compressed)

    def _compress_plain(self, text: str) -> str:
        """压缩纯文本：基本的格式清理"""
        lines = text.split("\n")
        compressed = []
        prev_blank = False

        for line in lines:
            stripped = line.strip()
            if not stripped:
                if not prev_blank:
                    compressed.append("")
                    prev_blank = True
                continue
            prev_blank = False
            compressed.append(re.sub(r"  +", " ", stripped))

        return "\n".join(compressed)

    def _find_common_prefix(self, lines: list) -> str:
        """找出多行日志的公共前缀"""
        non_empty = [line for line in lines if line.strip()]
        if len(non_empty) < 2:
            return ""

        prefix = non_empty[0]
        for line in non_empty[1:]:
            # 逐字符比较
            i = 0
            while i < min(len(prefix), len(line)) and prefix[i] == line[i]:
                i += 1
            prefix = prefix[:i]
            if not prefix:
                return ""

        # 确保前缀以分隔符结尾（避免截断有意义的内容）
        if prefix and not prefix[-1] in " :-/|[]":
            # 回退到最后一个分隔符
            for sep in " :-/|[]":
                last_idx = prefix.rfind(sep)
                if last_idx > 0:
                    prefix = prefix[: last_idx + 1]
                    break

        return prefix
