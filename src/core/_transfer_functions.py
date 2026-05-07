"""传递函数抽象基类与工厂。"""

from abc import ABC, abstractmethod
from typing import ClassVar

import numpy as np


class TransferFunction(ABC):
    """三种环路组件传递函数的抽象基类。

    提供统一的接口，将用户参数转换为 python-control 传递函数对象。
    """

    # 子类注册表，key 为类型标识字符串
    _registry: ClassVar[dict[str, type["TransferFunction"]]] = {}

    @property
    @abstractmethod
    def name(self) -> str:
        """组件名称。"""
        ...

    @abstractmethod
    def to_control_sys(
        self, params: dict
    ) -> "control.TransferFunction":  # noqa: F821
        """将用户参数转换为 python-control 传递函数对象。

        Args:
            params: 参数字典。

        Returns:
            python-control TransferFunction 对象。
        """
        ...

    @abstractmethod
    def default_params(self) -> dict:
        """返回默认参数。

        Returns:
            参数字典。
        """
        ...

    @staticmethod
    def from_dict(data: dict) -> "TransferFunction":
        """工厂方法：从参数字典恢复传递函数实例。

        Args:
            data: 包含 'type' 键的字典。

        Returns:
            对应类型的 TransferFunction 子类实例。

        Raises:
            ValueError: 当 type 不在注册表中时。
        """
        tf_type = data.get("type", "")
        if tf_type not in TransferFunction._registry:
            raise ValueError(f"Unknown transfer function type: {tf_type!r}")
        return TransferFunction._registry[tf_type](data)

    def to_dict(self) -> dict:
        """序列化为字典（用于保存/加载）。

        Returns:
            包含类型标识和当前默认参数的字典。
        """
        return {"type": self.name, **self.default_params()}

    @classmethod
    def register(cls, tf_type: str) -> callable:
        """装饰器：注册子类到工厂注册表。

        用法：
            @TransferFunction.register("my_type")
            class MyTransferFunction(TransferFunction):
                ...
        """
        def decorator(subclass: type["TransferFunction"]) -> type["TransferFunction"]:
            cls._registry[tf_type] = subclass
            return subclass
        return decorator


# 辅助函数：生成对数频率数组
def logspace(low: float, high: float, num: int) -> np.ndarray:
    """生成对数等间距的频率数组。

    Args:
        low: 最低频率 (Hz)。
        high: 最高频率 (Hz)。
        num: 采样点数。

    Returns:
        对数等间距的频率数组。
    """
    return np.logspace(np.log10(low), np.log10(high), num)
