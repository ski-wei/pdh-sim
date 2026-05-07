"""环路组装器。"""

import control

from src.core._frequency_detector import FrequencyDetector
from src.core._laser_modulator import LaserModulator
from src.core._servo_controller import ServoController


class LoopBuilder:
    """PDH 环路组装器。

    将激光器调制、鉴频模块、伺服控制器三部分传递函数
    组合为完整的开环/闭环传递函数。

    负反馈约定：G/(1+G)

    Example:
        >>> laser = LaserModulator()
        >>> detector = FrequencyDetector()
        >>> controller = ServoController()
        >>> builder = LoopBuilder(laser, detector, controller)
        >>> tf_open = builder.build_open_loop()
        >>> tf_closed = builder.build_closed_loop()
    """

    def __init__(
        self,
        laser: LaserModulator,
        detector: FrequencyDetector,
        controller: ServoController,
    ) -> None:
        """初始化环路组装器。

        Args:
            laser: 激光器调制模块。
            detector: 鉴频模块。
            controller: 伺服控制器模块。
        """
        self._laser = laser
        self._detector = detector
        self._controller = controller

    def build_open_loop(self) -> control.TransferFunction:
        """构建开环传递函数。

        TF_open = TF_servo × TF_laser × TF_detector

        Returns:
            开环传递函数。
        """
        tf_laser = self._laser.to_control_sys(self._laser.default_params())
        tf_det = self._detector.to_control_sys(self._detector.default_params())
        tf_ctrl = self._controller.to_control_sys(self._controller.default_params())
        return tf_ctrl * tf_laser * tf_det

    def build_open_loop_with_params(
        self,
        laser_params: dict,
        detector_params: dict,
        controller_params: dict,
    ) -> control.TransferFunction:
        """使用指定参数构建开环传递函数（供多模型对比使用）。

        Args:
            laser_params: 激光器调制参数。
            detector_params: 鉴频模块参数。
            controller_params: 伺服控制器参数。

        Returns:
            开环传递函数。
        """
        tf_laser = self._laser.to_control_sys(laser_params)
        tf_det = self._detector.to_control_sys(detector_params)
        tf_ctrl = self._controller.to_control_sys(controller_params)
        return tf_ctrl * tf_laser * tf_det

    def build_closed_loop(
        self,
        tf_open: control.TransferFunction | None = None,
    ) -> control.TransferFunction:
        """构建闭环传递函数（负反馈）。

        TF_closed = TF_open / (1 + TF_open)

        Args:
            tf_open: 开环传递函数。若为 None，则使用默认参数重新构建。

        Returns:
            闭环传递函数。
        """
        if tf_open is None:
            tf_open = self.build_open_loop()
        return tf_open / (1 + tf_open)

    def get_loop_gain_margin(self) -> tuple[float, float]:
        """计算增益裕量和相位裕量。

        Returns:
            (增益裕量 (dB), 相位裕量 (deg)) 元组。
        """
        tf_open = self.build_open_loop()
        gm, pm = control.margin(tf_open)
        return float(gm), float(pm)
