"""伺服控制器模块。"""

import control
import numpy as np

from src.core._transfer_functions import TransferFunction


class ServoController(TransferFunction):
    """伺服控制器（补偿网络）传递函数。

    用于整形环路开环传递函数以满足稳定性与性能要求。
    用户最常调整的部分。

    Attributes:
        name: 组件名称，固定为 "controller"。

    Supported types:
        - zero: 纯比例增益
        - pi: PI 控制器，K_P + K_I/s
        - pid: PID 控制器，K_P + K_I/s + K_D*s
        - first_order: 一阶低通形式的控制器
        - second_order: 二阶有源滤波器形式
    """

    name = "controller"

    def default_params(self) -> dict:
        """返回默认参数。"""
        return {
            "type": "pi",
            "gain": 1e4,      # 直流增益
            "zero_freq": 1e3,  # 零点频率 (Hz)，用于 PI/PID
            "pole_freq": 1e5,  # 极点频率 (Hz)，用于 PID
        }

    def to_control_sys(self, params: dict) -> control.TransferFunction:
        """将用户参数转换为 python-control 传递函数对象。

        Args:
            params: 包含 type, gain, zero_freq, pole_freq 的字典。

        Returns:
            python-control TransferFunction 对象。
        """
        s = control.tf("s")
        gain = params["gain"]
        servo_type = params["type"]

        if servo_type == "zero":
            tf = gain * control.tf([1], [1])

        elif servo_type == "pi":
            kp = gain
            ki = gain * params["zero_freq"]
            tf = kp + ki / s

        elif servo_type == "pid":
            kp = gain
            ki = gain * params["zero_freq"]
            kd = gain / params["pole_freq"]
            tf = kp + ki / s + kd * s

        elif servo_type == "first_order":
            wc = 2 * np.pi * params["zero_freq"]
            tf = gain / (1 + s / wc)

        elif servo_type == "second_order":
            wc = 2 * np.pi * params["zero_freq"]
            zeta = 1.0  # 阻尼比，固定为 1（临界阻尼）
            num = gain * wc ** 2
            den = [1, 2 * zeta * wc, wc ** 2]
            tf = control.tf(num, den)

        else:
            raise ValueError(f"Unknown servo controller type: {servo_type!r}")

        return tf
