# -*- coding: utf-8 -*-
"""
压缩策略基类

定义所有压缩策略的抽象接口，确保策略实现的一致性。
"""

from abc import ABC, abstractmethod


class CompressionStrategy(ABC):
    """压缩策略抽象基类，所有具体策略必须继承此类。"""

    @property
    @abstractmethod
    def name(self) -> str:
        """策略名称"""
        raise NotImplementedError

    @property
    @abstractmethod
    def description(self) -> str:
        """策略描述"""
        raise NotImplementedError

    @abstractmethod
    def compress(self, text: str) -> str:
        """
        对输入文本执行压缩。

        Args:
            text: 待压缩的原始文本

        Returns:
            压缩后的文本
        """
        raise NotImplementedError

    @abstractmethod
    def estimate_savings(self, text: str) -> float:
        """
        预估该策略对给定文本的压缩节省百分比。

        Args:
            text: 待评估的原始文本

        Returns:
            预估节省百分比，范围 0.0 ~ 100.0
        """
        raise NotImplementedError
