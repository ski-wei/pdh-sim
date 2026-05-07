"""鉴频模块。"""

from src.core._transfer_functions import TransferFunction


class FrequencyDetector(TransferFunction):
    """鉴频模块传递函数。

    将光电探测器检测到的光功率信号转换为误差信号。
    传递函数形式：
        TF_detector(s) = dc_gain / (1 + s / (2π·cavity_linewidth))
                         × exp(-s · delay)

    其中 exp(-s·delay) 使用 Padé [4/4] 近似实现。

    Attributes:
        name: 组件名称，固定为 "detector"。
    """

    name = "detector"

    def default_params(self) -> dict:
        """返回默认参数。"""
        return {
            "dc_gain": 1.0,        # 直流增益（归一化，无量纲）
            "cavity_linewidth": 1e5,  # F-P 腔线宽 (Hz)
            "delay": 100e-9,         # 等效延迟 (s)，默认 100 ns
        }

    def to_control_sys(self, params: dict) -> "control.TransferFunction":  # noqa: F821
        """将用户参数转换为 python-control 传递函数对象。

        Args:
            params: 包含 dc_gain, cavity_linewidth, delay 的字典。

        Returns:
            python-control TransferFunction 对象。
        """
        import control
        import numpy as np

        s = control.tf("s")
        dc_gain = params["dc_gain"]
        lw = params["cavity_linewidth"]  # F-P 腔线宽 (Hz)
        delay = params["delay"]          # 等效延迟 (s)

        # 一阶低通环节（转折频率由腔线宽决定）
        wc = 2 * np.pi * lw
        tf_lowpass = dc_gain / (1 + s / wc)

        # Padé [4/4] 近似延迟（python-control 内置）
        tf_delay = control.exp(-s * delay)

        return tf_lowpass * tf_delay
