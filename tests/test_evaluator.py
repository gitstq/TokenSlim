# -*- coding: utf-8 -*-
"""
TokenSlim 评估器单元测试

测试压缩质量评估器的各项功能。
"""

import os
import sys
import unittest

# 确保可以导入项目模块
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from tokenslim.core.evaluator import CompressionEvaluator


class TestCompressionEvaluator(unittest.TestCase):
    """压缩质量评估器测试"""

    def setUp(self):
        """初始化评估器"""
        self.evaluator = CompressionEvaluator()

    def test_evaluate_basic(self):
        """测试基本评估"""
        original = "Hello world this is a test"
        compressed = "Hello world test"
        stats = self.evaluator.evaluate(original, compressed)

        self.assertIn("compression_ratio", stats)
        self.assertGreater(stats["compression_ratio"], 0)
        self.assertIn("estimated_token_savings", stats)
        self.assertIn("semantic_preservation_score", stats)
        self.assertIn("structure_preservation", stats)

    def test_evaluate_empty(self):
        """测试空文本评估"""
        stats = self.evaluator.evaluate("", "")
        self.assertEqual(stats["compression_ratio"], 0)
        self.assertEqual(stats["semantic_preservation_score"], 1.0)

    def test_evaluate_no_compression(self):
        """测试无压缩评估"""
        text = "Hello world"
        stats = self.evaluator.evaluate(text, text)
        self.assertEqual(stats["compression_ratio"], 0)

    def test_keyword_overlap(self):
        """测试关键词重叠率"""
        original = "The system has 42 servers running Python code"
        compressed = "System has 42 servers Python"
        overlap = self.evaluator.keyword_overlap(original, compressed)

        self.assertGreater(overlap, 0)
        self.assertLessEqual(overlap, 1.0)

    def test_keyword_overlap_empty(self):
        """测试空文本关键词重叠"""
        self.assertEqual(self.evaluator.keyword_overlap("", ""), 1.0)

    def test_keyword_overlap_no_keywords(self):
        """测试无关键词文本"""
        self.assertEqual(self.evaluator.keyword_overlap("a an the", "is are"), 1.0)

    def test_estimate_tokens_english(self):
        """测试英文token估算"""
        text = "Hello world this is a test"
        tokens = self.evaluator.estimate_tokens(text)
        self.assertGreater(tokens, 0)
        # 英文约4字符/token
        self.assertLessEqual(tokens, len(text))

    def test_estimate_tokens_chinese(self):
        """测试中文token估算"""
        text = "你好世界测试"
        tokens = self.evaluator.estimate_tokens(text)
        self.assertGreater(tokens, 0)

    def test_estimate_tokens_empty(self):
        """测试空文本token估算"""
        self.assertEqual(self.evaluator.estimate_tokens(""), 0)

    def test_estimate_tokens_mixed(self):
        """测试混合文本token估算"""
        text = "Hello 你好 42 test 测试"
        tokens = self.evaluator.estimate_tokens(text)
        self.assertGreater(tokens, 0)

    def test_semantic_preservation_numbers(self):
        """测试数字保留"""
        original = "There are 42 items and 100 users"
        compressed = "42 items 100 users"
        stats = self.evaluator.evaluate(original, compressed)
        self.assertGreater(stats["semantic_preservation_score"], 0.5)

    def test_semantic_preservation_terms(self):
        """测试技术术语保留"""
        original = "The HttpResponse class handles requests"
        compressed = "HttpResponse handles requests"
        stats = self.evaluator.evaluate(original, compressed)
        self.assertGreater(stats["semantic_preservation_score"], 0.5)

    def test_structure_preservation(self):
        """测试结构保留度"""
        original = "Paragraph one.\n\nParagraph two.\n\nParagraph three."
        compressed = "Paragraph one.\n\nParagraph two.\n\nParagraph three."
        stats = self.evaluator.evaluate(original, compressed)
        self.assertGreater(stats["structure_preservation"], 0.5)

    def test_structure_preservation_reduced(self):
        """测试结构减少时的保留度"""
        original = "Paragraph one.\n\nParagraph two.\n\nParagraph three."
        compressed = "Paragraph one. Paragraph two."
        stats = self.evaluator.evaluate(original, compressed)
        self.assertGreater(stats["structure_preservation"], 0)
        self.assertLessEqual(stats["structure_preservation"], 1.0)


if __name__ == "__main__":
    unittest.main()
