# -*- coding: utf-8 -*-
"""
配置管理模块

管理TokenSlim的默认配置和自定义配置加载。
"""

import json
import os
from typing import Dict, Optional

# 默认配置
DEFAULT_CONFIG: Dict = {
    # 启用的压缩策略
    "enabled_strategies": [
        "whitespace",
        "semantic",
        "structural",
        "multilingual",
    ],

    # 空白压缩策略参数
    "whitespace": {
        "max_blank_lines": 1,       # 最大保留空行数
        "min_indent": 2,            # 最小缩进空格数
        "compress_ratio": 0.5,      # 缩进压缩比
    },

    # 语义压缩策略参数
    "semantic": {
        "min_sentence_length": 5,   # 最短保留句子长度
        "merge_threshold": 0.8,     # 重复句子合并阈值
    },

    # 结构压缩策略参数
    "structural": {
        "json_compact": True,       # JSON紧凑输出
        "code_remove_comments": True,  # 移除代码注释
        "code_remove_blank_lines": True,  # 移除代码空行
    },

    # 多语言策略参数
    "multilingual": {
        "chinese_punct_compress": True,   # 中文标点压缩
        "japanese_particle_compress": True,  # 日文助词压缩
        "korean_particle_compress": True,   # 韩文助词压缩
    },

    # 语言检测设置
    "language_detection": {
        "min_chars": 10,            # 最少字符数才进行语言检测
        "confidence_threshold": 0.5,  # 置信度阈值
    },

    # 评估器设置
    "evaluator": {
        "cjk_chars_per_token": 1.5,    # CJK字符/token比
        "latin_chars_per_token": 4.0,  # 拉丁字符/token比
    },
}


def load_config(config_path: Optional[str] = None) -> Dict:
    """
    加载配置

    支持从JSON文件加载配置，并与默认配置合并。

    Args:
        config_path: 配置文件路径。如果为None，返回默认配置。

    Returns:
        合并后的配置字典
    """
    config = DEFAULT_CONFIG.copy()

    if config_path is None:
        return config

    if not os.path.exists(config_path):
        raise FileNotFoundError(f"配置文件不存在: {config_path}")

    try:
        with open(config_path, "r", encoding="utf-8") as f:
            user_config = json.load(f)
    except json.JSONDecodeError as e:
        raise ValueError(f"配置文件格式错误: {e}")

    # 深度合并用户配置到默认配置
    config = _deep_merge(config, user_config)

    return config


def _deep_merge(base: Dict, override: Dict) -> Dict:
    """
    深度合并两个字典

    Args:
        base: 基础字典
        override: 覆盖字典

    Returns:
        合并后的新字典
    """
    result = base.copy()

    for key, value in override.items():
        if (
            key in result
            and isinstance(result[key], dict)
            and isinstance(value, dict)
        ):
            result[key] = _deep_merge(result[key], value)
        else:
            result[key] = value

    return result
