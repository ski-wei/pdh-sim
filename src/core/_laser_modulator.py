"""激光器调制模块。"""

from src.core._transfer_functions import TransferFunction


@TransferFunction.register("first_order")
class LaserModulator(TransferFunction):
    """激光器调制传递函数。

    将误差信号转换为激光器频率/相位调制输出。
    典型模型包括调制灵敏度（MODV, MHz/V）和激光器动态响应。

    Attributes:
        name: 组件名称，固定为 "laser"。

    Supported types:
        - first_order: 一阶低通响应
        - pure_integrator: 纯积分器
        - delay: 仅含延迟（Padé 近似）
    """

    name = "laser"

    def default_params(self) -> dict:
        """返回默认参数。"""
        return {
            "type": "first_order",
            "modv": 1.0,       # MHz/V
            "bandwidth": 1e6,   # Hz
            "delay": 0.0,      # s
        }

    def to_control_sys(self, params: dict) -> "control.TransferFunction":  # noqa: F821
        """将用户参数转换为 python-control 传递函数对象。

        Args:
            params: 包含 modv, type, bandwidth, delay 的字典。

        Returns:
            python-control TransferFunction 对象。
        """
        import control
        import numpy as np

        s = control.tf("s")
        modv = params["modv"] * 1e6  # MHz/V → Hz/V
        mod_type = params["type"]

        if mod_type == "first_order":
            wc = 2 * np.pi * params["bandwidth"]
            tf = modv / (1 + s / wc)
        elif mod_type == "pure_integrator":
            tf = modv / s
        elif mod_type == "delay":
            tf = modv * control.exp(-s * params["delay"])
        else:
            raise ValueError(f"Unknown laser modulator type: {mod_type!r}")

        return tf
