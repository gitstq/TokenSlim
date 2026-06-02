# -*- coding: utf-8 -*-
"""
TokenSlim 核心压缩引擎单元测试

测试TokenSlim主类的各项功能。
"""

import json
import os
import sys
import tempfile
import unittest

# 确保可以导入项目模块
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from tokenslim.core.compressor import TokenSlim
from tokenslim.core.evaluator import CompressionEvaluator


class TestTokenSlim(unittest.TestCase):
    """TokenSlim主压缩器测试"""

    def setUp(self):
        """初始化压缩器"""
        self.compressor = TokenSlim()

    def test_default_strategies(self):
        """测试默认策略加载"""
        self.assertIn("whitespace", self.compressor.strategies)
        self.assertIn("semantic", self.compressor.strategies)
        self.assertIn("structural", self.compressor.strategies)
        self.assertIn("multilingual", self.compressor.strategies)

    def test_custom_strategies(self):
        """测试自定义策略组合"""
        compressor = TokenSlim(strategies=["whitespace", "semantic"])
        self.assertIn("whitespace", compressor.strategies)
        self.assertIn("semantic", compressor.strategies)
        self.assertNotIn("structural", compressor.strategies)

    def test_compress_auto(self):
        """测试自动压缩"""
        text = "Hello    world   \n\n\nTest   text"
        result = self.compressor.compress(text, strategy="auto")
        self.assertIsNotNone(result)
        self.assertLess(len(result), len(text))

    def test_compress_whitespace(self):
        """测试空白压缩策略"""
        text = "Hello    world"
        result = self.compressor.compress(text, strategy="whitespace")
        self.assertNotIn("    ", result)

    def test_compress_semantic(self):
        """测试语义压缩策略"""
        text = "in order to complete the task"
        result = self.compressor.compress(text, strategy="semantic")
        self.assertNotIn("in order to", result)

    def test_compress_structural(self):
        """测试结构压缩策略"""
        text = json.dumps({"key": "value"}, indent=4)
        result = self.compressor.compress(text, strategy="structural")
        self.assertNotIn("    ", result)

    def test_compress_aggressive(self):
        """测试激进压缩策略"""
        text = "in order to    complete   \n\n\n\nthe task"
        result = self.compressor.compress(text, strategy="aggressive")
        self.assertLess(len(result), len(text))

    def test_invalid_strategy(self):
        """测试无效策略"""
        with self.assertRaises(ValueError):
            self.compressor.compress("test", strategy="nonexistent")

    def test_empty_text(self):
        """测试空文本"""
        self.assertEqual(self.compressor.compress(""), "")
        self.assertEqual(self.compressor.compress("   "), "")

    def test_batch_compress(self):
        """测试批量压缩"""
        texts = [
            "Hello    world",
            "in order to test",
            "json: " + json.dumps({"a": 1}, indent=4),
        ]
        results = self.compressor.batch_compress(texts)
        self.assertEqual(len(results), len(texts))
        for original, compressed in zip(texts, results):
            self.assertLessEqual(len(compressed), len(original))

    def test_compress_file(self):
        """测试文件压缩"""
        # 创建临时文件
        with tempfile.NamedTemporaryFile(
            mode="w", suffix=".txt", delete=False, encoding="utf-8"
        ) as f:
            f.write("Hello    world   \n\n\nTest   text")
            temp_path = f.name

        try:
            result = self.compressor.compress_file(temp_path)
            self.assertIsNotNone(result)
            self.assertLess(len(result), len("Hello    world   \n\n\nTest   text"))
        finally:
            os.unlink(temp_path)

    def test_compress_file_not_found(self):
        """测试文件不存在"""
        with self.assertRaises(FileNotFoundError):
            self.compressor.compress_file("/nonexistent/file.txt")

    def test_get_stats(self):
        """测试统计信息"""
        original = "Hello    world   \n\n\nTest   text"
        compressed = self.compressor.compress(original)
        stats = self.compressor.get_stats(original, compressed)

        self.assertIn("compression_ratio", stats)
        self.assertIn("estimated_token_savings", stats)
        self.assertIn("semantic_preservation_score", stats)
        self.assertIn("structure_preservation", stats)
        self.assertIn("original_length", stats)
        self.assertIn("compressed_length", stats)
        self.assertGreater(stats["compression_ratio"], 0)

    def test_get_stats_empty(self):
        """测试空文本统计"""
        stats = self.compressor.get_stats("", "")
        self.assertEqual(stats["compression_ratio"], 0)
        self.assertEqual(stats["original_tokens"], 0)


class TestTokenSlimChinese(unittest.TestCase):
    """TokenSlim中文压缩测试"""

    def setUp(self):
        """初始化压缩器"""
        self.compressor = TokenSlim()

    def test_chinese_text(self):
        """测试中文文本压缩"""
        text = "你好！！这个世界！！怎么样？？"
        result = self.compressor.compress(text)
        self.assertNotIn("！！", result)
        self.assertNotIn("？？", result)

    def test_mixed_language(self):
        """测试中英混合文本"""
        text = "Hello   世界   Test  测试"
        result = self.compressor.compress(text)
        self.assertNotIn("   ", result)


if __name__ == "__main__":
    unittest.main()
