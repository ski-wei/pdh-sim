"""传递函数参数编辑控件。"""

from typing import Any

from PySide6.QtCore import Signal
from PySide6.QtWidgets import (
    QComboBox,
    QDoubleSpinBox,
    QFormLayout,
    QGroupBox,
    QLabel,
    QPushButton,
    QVBoxLayout,
    QWidget,
)


class TransferFunctionEditor(QWidget):
    """传递函数参数编辑控件。

    根据所选组件类型动态构建表单。
    用户修改参数时发出 params_changed 信号。
    用户点击"计算"按钮时发出 calculation_requested 信号。

    Signals:
        params_changed: 参数字典变更时发出。
        calculation_requested: 用户请求重新计算时发出。
    """

    params_changed = Signal(dict)
    calculation_requested = Signal()

    def __init__(self) -> None:
        """初始化控件。"""
        super().__init__()
        self._current_component = "laser"
        self._laser_params: dict[str, Any] = {}
        self._detector_params: dict[str, Any] = {}
        self._controller_params: dict[str, Any] = {}

        self._init_ui()

    def _init_ui(self) -> None:
        """初始化 UI。"""
        layout = QVBoxLayout(self)

        # 组件标识
        self._component_label = QLabel("激光器调制 (Laser)")
        layout.addWidget(self._component_label)

        # 动态表单区域
        self._form_container = QWidget()
        self._form_layout = QFormLayout(self._form_container)
        layout.addWidget(self._form_container)

        # 计算按钮
        calc_btn = QPushButton("计算 Bode 图")
        calc_btn.clicked.connect(self.calculation_requested.emit)
        layout.addWidget(calc_btn)

        self._build_laser_form()
        self._build_detector_form()
        self._build_controller_form()
        self._show_form("laser")

    def _build_laser_form(self) -> None:
        """构建激光器调制表单。"""
        group = QGroupBox("激光器调制参数")
        form = QFormLayout(group)

        # 类型选择
        self._laser_type = QComboBox()
        self._laser_type.addItems(["first_order", "pure_integrator", "delay"])
        self._laser_type.currentTextChanged.connect(
            lambda t: self._on_param_changed("type", t)
        )
        form.addRow("类型:", self._laser_type)

        # 调制灵敏度
        self._laser_modv = QDoubleSpinBox()
        self._laser_modv.setRange(0.0, 1e6)
        self._laser_modv.setValue(1.0)
        self._laser_modv.setSuffix(" MHz/V")
        self._laser_modv.valueChanged.connect(
            lambda v: self._on_param_changed("modv", v)
        )
        form.addRow("调制灵敏度:", self._laser_modv)

        # 调制带宽
        self._laser_bandwidth = QDoubleSpinBox()
        self._laser_bandwidth.setRange(1.0, 1e12)
        self._laser_bandwidth.setValue(1e6)
        self._laser_bandwidth.setSuffix(" Hz")
        self._laser_bandwidth.valueChanged.connect(
            lambda v: self._on_param_changed("bandwidth", v)
        )
        form.addRow("调制带宽:", self._laser_bandwidth)

        # 调制延迟
        self._laser_delay = QDoubleSpinBox()
        self._laser_delay.setRange(0.0, 1.0)
        self._laser_delay.setValue(0.0)
        self._laser_delay.setSuffix(" s")
        self._laser_delay.valueChanged.connect(
            lambda v: self._on_param_changed("delay", v)
        )
        form.addRow("调制延迟:", self._laser_delay)

        self._laser_form = group

    def _build_detector_form(self) -> None:
        """构建鉴频模块表单。"""
        group = QGroupBox("鉴频模块参数")
        form = QFormLayout(group)

        # 直流增益
        self._detector_dc_gain = QDoubleSpinBox()
        self._detector_dc_gain.setRange(0.0, 1e6)
        self._detector_dc_gain.setValue(1.0)
        self._detector_dc_gain.valueChanged.connect(
            lambda v: self._on_param_changed("dc_gain", v)
        )
        form.addRow("直流增益:", self._detector_dc_gain)

        # F-P 腔线宽
        self._detector_linewidth = QDoubleSpinBox()
        self._detector_linewidth.setRange(1.0, 1e12)
        self._detector_linewidth.setValue(1e5)
        self._detector_linewidth.setSuffix(" Hz")
        self._detector_linewidth.valueChanged.connect(
            lambda v: self._on_param_changed("cavity_linewidth", v)
        )
        form.addRow("F-P腔线宽:", self._detector_linewidth)

        # 等效延迟
        self._detector_delay = QDoubleSpinBox()
        self._detector_delay.setRange(0.0, 1.0)
        self._detector_delay.setValue(100e-9)
        self._detector_delay.setSuffix(" s")
        self._detector_delay.setDecimals(9)
        self._detector_delay.valueChanged.connect(
            lambda v: self._on_param_changed("delay", v)
        )
        form.addRow("等效延迟:", self._detector_delay)

        self._detector_form = group

    def _build_controller_form(self) -> None:
        """构建伺服控制器表单。"""
        group = QGroupBox("伺服控制器参数")
        form = QFormLayout(group)

        # 类型选择
        self._controller_type = QComboBox()
        self._controller_type.addItems([
            "zero", "pi", "pid", "first_order", "second_order"
        ])
        self._controller_type.currentTextChanged.connect(
            lambda t: self._on_param_changed("type", t)
        )
        form.addRow("类型:", self._controller_type)

        # 直流增益
        self._controller_gain = QDoubleSpinBox()
        self._controller_gain.setRange(0.0, 1e12)
        self._controller_gain.setValue(1e4)
        self._controller_gain.setDecimals(0)
        self._controller_gain.valueChanged.connect(
            lambda v: self._on_param_changed("gain", v)
        )
        form.addRow("直流增益:", self._controller_gain)

        # 零点频率
        self._controller_zero = QDoubleSpinBox()
        self._controller_zero.setRange(0.0, 1e12)
        self._controller_zero.setValue(1e3)
        self._controller_zero.setSuffix(" Hz")
        self._controller_zero.valueChanged.connect(
            lambda v: self._on_param_changed("zero_freq", v)
        )
        form.addRow("零点频率:", self._controller_zero)

        # 极点频率
        self._controller_pole = QDoubleSpinBox()
        self._controller_pole.setRange(0.0, 1e12)
        self._controller_pole.setValue(1e5)
        self._controller_pole.setSuffix(" Hz")
        self._controller_pole.valueChanged.connect(
            lambda v: self._on_param_changed("pole_freq", v)
        )
        form.addRow("极点频率:", self._controller_pole)

        self._controller_form = group

    def _show_form(self, component: str) -> None:
        """显示指定组件的表单。"""
        # 隐藏所有表单
        self._laser_form.hide()
        self._detector_form.hide()
        self._controller_form.hide()

        # 显示目标表单
        if component == "laser":
            self._laser_form.show()
            self._component_label.setText("激光器调制 (Laser)")
        elif component == "detector":
            self._detector_form.show()
            self._component_label.setText("鉴频模块 (Detector)")
        elif component == "controller":
            self._controller_form.show()
            self._component_label.setText("伺服控制器 (Controller)")

        self._current_component = component

    def set_component(self, component: str) -> None:
        """切换当前组件。

        Args:
            component: "laser" | "detector" | "controller"。
        """
        self._show_form(component)

    def set_params(
        self,
        laser_params: dict[str, Any],
        detector_params: dict[str, Any],
        controller_params: dict[str, Any],
    ) -> None:
        """批量设置参数。

        Args:
            laser_params: 激光器调制参数。
            detector_params: 鉴频模块参数。
            controller_params: 伺服控制器参数。
        """
        self._laser_params = laser_params
        self._detector_params = detector_params
        self._controller_params = controller_params

        # 更新激光器表单
        self._laser_type.setCurrentText(laser_params.get("type", "first_order"))
        self._laser_modv.setValue(laser_params.get("modv", 1.0))
        self._laser_bandwidth.setValue(laser_params.get("bandwidth", 1e6))
        self._laser_delay.setValue(laser_params.get("delay", 0.0))

        # 更新鉴频模块表单
        self._detector_dc_gain.setValue(detector_params.get("dc_gain", 1.0))
        self._detector_linewidth.setValue(detector_params.get("cavity_linewidth", 1e5))
        self._detector_delay.setValue(detector_params.get("delay", 100e-9))

        # 更新伺服控制器表单
        self._controller_type.setCurrentText(controller_params.get("type", "pi"))
        self._controller_gain.setValue(controller_params.get("gain", 1e4))
        self._controller_zero.setValue(controller_params.get("zero_freq", 1e3))
        self._controller_pole.setValue(controller_params.get("pole_freq", 1e5))

    def get_current_params(self) -> dict[str, Any]:
        """返回当前组件的参数。

        Returns:
            参数字典。
        """
        if self._current_component == "laser":
            return self._laser_params.copy()
        elif self._current_component == "detector":
            return self._detector_params.copy()
        elif self._current_component == "controller":
            return self._controller_params.copy()
        return {}

    def _on_param_changed(self, key: str, value: Any) -> None:
        """参数变更处理。

        Args:
            key: 参数名。
            value: 参数值。
        """
        if self._current_component == "laser":
            self._laser_params[key] = value
        elif self._current_component == "detector":
            self._detector_params[key] = value
        elif self._current_component == "controller":
            self._controller_params[key] = value

        self.params_changed.emit(self.get_current_params())
