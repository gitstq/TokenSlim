# -*- coding: utf-8 -*-
"""
TokenSlim 压缩策略单元测试

测试各种压缩策略的正确性和效果。
"""

import json
import os
import sys
import unittest

# 确保可以导入项目模块
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from tokenslim.core.strategies.whitespace import WhitespaceStrategy
from tokenslim.core.strategies.semantic import SemanticStrategy
from tokenslim.core.strategies.structural import StructuralStrategy
from tokenslim.core.strategies.multilingual import MultilingualStrategy


class TestWhitespaceStrategy(unittest.TestCase):
    """空白压缩策略测试"""

    def setUp(self):
        """初始化策略实例"""
        self.strategy = WhitespaceStrategy()

    def test_name_and_description(self):
        """测试策略名称和描述"""
        self.assertEqual(self.strategy.name, "whitespace")
        self.assertIsNotNone(self.strategy.description)

    def test_collapse_multiple_spaces(self):
        """测试连续空格压缩"""
        text = "hello    world   test"
        result = self.strategy.compress(text)
        self.assertIn("hello", result)
        self.assertIn("world", result)
        self.assertNotIn("    ", result)

    def test_collapse_blank_lines(self):
        """测试空行压缩"""
        text = "line1\n\n\n\nline2"
        result = self.strategy.compress(text)
        # 最多保留一个空行
        self.assertTrue(result.count("\n\n") <= 1)

    def test_strip_lines(self):
        """测试行首行尾空白移除"""
        text = "  hello  \n  world  "
        result = self.strategy.compress(text)
        self.assertFalse(result.startswith("  "))
        self.assertFalse(result.endswith("  "))

    def test_compress_indentation(self):
        """测试缩进压缩"""
        text = "        indented line"
        result = self.strategy.compress(text)
        # 缩进应该被减半
        leading = len(result) - len(result.lstrip(" "))
        self.assertLess(leading, 8)

    def test_empty_text(self):
        """测试空文本"""
        self.assertEqual(self.strategy.compress(""), "")
        self.assertEqual(self.strategy.compress("   "), "")

    def test_estimate_savings(self):
        """测试节省率估算"""
        text = "hello    world   \n\n\n\ntest   "
        savings = self.strategy.estimate_savings(text)
        self.assertGreater(savings, 0)
        self.assertLessEqual(savings, 100)


class TestSemanticStrategy(unittest.TestCase):
    """语义压缩策略测试"""

    def setUp(self):
        """初始化策略实例"""
        self.strategy = SemanticStrategy()

    def test_name_and_description(self):
        """测试策略名称和描述"""
        self.assertEqual(self.strategy.name, "semantic")
        self.assertIsNotNone(self.strategy.description)

    def test_redundant_phrase_removal(self):
        """测试冗余短语移除"""
        text = "in order to complete the task"
        result = self.strategy.compress(text)
        self.assertNotIn("in order to", result)
        self.assertIn("to", result)

    def test_filler_word_removal(self):
        """测试填充词移除"""
        text = "very very important"
        result = self.strategy.compress(text)
        self.assertNotIn("very very", result)

    def test_merge_repeated_sentences(self):
        """测试重复句子合并"""
        text = "This is a test. This is a test. Another sentence."
        result = self.strategy.compress(text)
        # 重复句子应该只保留一个
        self.assertEqual(result.count("This is a test"), 1)

    def test_preserve_numbers(self):
        """测试数字保留"""
        text = "There are 42 items worth 100 dollars"
        result = self.strategy.compress(text)
        self.assertIn("42", result)
        self.assertIn("100", result)

    def test_empty_text(self):
        """测试空文本"""
        self.assertEqual(self.strategy.compress(""), "")

    def test_estimate_savings(self):
        """测试节省率估算"""
        text = "It is important to note that this is a very very long text with many redundant words"
        savings = self.strategy.estimate_savings(text)
        self.assertGreater(savings, 0)

    def test_long_redundant_phrase(self):
        """测试长冗余短语"""
        text = "due to the fact that the system failed"
        result = self.strategy.compress(text)
        self.assertNotIn("due to the fact that", result)


class TestStructuralStrategy(unittest.TestCase):
    """结构压缩策略测试"""

    def setUp(self):
        """初始化策略实例"""
        self.strategy = StructuralStrategy()

    def test_name_and_description(self):
        """测试策略名称和描述"""
        self.assertEqual(self.strategy.name, "structural")
        self.assertIsNotNone(self.strategy.description)

    def test_json_compression(self):
        """测试JSON压缩"""
        text = json.dumps({
            "name": "test",
            "value": 42,
            "items": [1, 2, 3]
        }, indent=4)
        result = self.strategy.compress(text)
        # 压缩后应该没有缩进
        self.assertNotIn("    ", result)
        # 验证JSON仍然有效
        parsed = json.loads(result)
        self.assertEqual(parsed["name"], "test")

    def test_code_compression(self):
        """测试代码压缩"""
        text = """# This is a comment
def hello():
    # Another comment
    print("hello")
    # Yet another comment
    return True
"""
        result = self.strategy.compress(text)
        # 注释应该被移除
        self.assertNotIn("# This is a comment", result)
        # 空行应该被移除
        self.assertNotIn("\n\n", result)

    def test_log_compression(self):
        """测试日志压缩"""
        text = """[2024-01-15 10:30:45.123] [INFO] server started
[2024-01-15 10:30:46.456] [INFO] client connected
[2024-01-15 10:30:47.789] [ERROR] connection failed"""
        result = self.strategy.compress(text)
        # 时间戳应该被简化
        self.assertNotIn("2024-01-15", result)

    def test_markdown_compression(self):
        """测试Markdown压缩"""
        text = """# Title



## Section 1



Some text here.



## Section 2



More text."""
        result = self.strategy.compress(text)
        # 连续空行应该被压缩
        self.assertTrue(result.count("\n\n") < text.count("\n\n"))

    def test_plain_text(self):
        """测试纯文本压缩"""
        text = "Hello   world   \n\n\nTest   text"
        result = self.strategy.compress(text)
        self.assertIsNotNone(result)

    def test_empty_text(self):
        """测试空文本"""
        self.assertEqual(self.strategy.compress(""), "")

    def test_estimate_savings(self):
        """测试节省率估算"""
        text = json.dumps({"key": "value"}, indent=4)
        savings = self.strategy.estimate_savings(text)
        self.assertGreater(savings, 0)


class TestMultilingualStrategy(unittest.TestCase):
    """多语言优化策略测试"""

    def setUp(self):
        """初始化策略实例"""
        self.strategy = MultilingualStrategy()

    def test_name_and_description(self):
        """测试策略名称和描述"""
        self.assertEqual(self.strategy.name, "multilingual")
        self.assertIsNotNone(self.strategy.description)

    def test_chinese_punctuation(self):
        """测试中文标点压缩"""
        text = "你好！！怎么样？？"
        result = self.strategy.compress(text)
        self.assertNotIn("！！", result)
        self.assertNotIn("？？", result)

    def test_chinese_ellipsis(self):
        """测试中文省略号压缩"""
        text = "然后……就这样……"
        result = self.strategy.compress(text)
        self.assertNotIn("……", result)

    def test_fullwidth_space(self):
        """测试全角空格压缩"""
        text = "你好\u3000\u3000\u3000世界"
        result = self.strategy.compress(text)
        # 连续全角空格应该被压缩
        self.assertTrue(result.count("\u3000") < 3)

    def test_mixed_language_whitespace(self):
        """测试混合语言空白优化"""
        text = "中文  English  文本"
        result = self.strategy.compress(text)
        # 中英文之间的多余空格应该被压缩
        self.assertNotIn("  ", result)

    def test_empty_text(self):
        """测试空文本"""
        self.assertEqual(self.strategy.compress(""), "")

    def test_detect_languages(self):
        """测试语言检测"""
        languages = self.strategy._detect_languages("Hello world 你好世界")
        self.assertIn("chinese", languages)
        self.assertIn("english", languages)

    def test_estimate_savings(self):
        """测试节省率估算"""
        text = "你好！！世界？？"
        savings = self.strategy.estimate_savings(text)
        self.assertGreater(savings, 0)


if __name__ == "__main__":
    unittest.main()
