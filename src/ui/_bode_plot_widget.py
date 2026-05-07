"""Bode 图显示控件。"""

from typing import Any

from matplotlib.backends.backend_qtagg import FigureCanvasQTAgg
from matplotlib.figure import Figure
from PySide6.QtWidgets import QSizePolicy, QVBoxLayout, QWidget

from src.core._bode_analysis import BodeResult


class BodePlotWidget(QWidget):
    """Bode 图显示控件。

    使用 matplotlib FigureCanvasQTAgg 嵌入 Qt，
    绘制幅值和相位双图，上下排列，共享 x 轴。

    Attributes:
        None
    """

    def __init__(self) -> None:
        """初始化控件。"""
        super().__init__()
        self._init_ui()
        self._comparison_models: list[dict[str, Any]] = []

    def _init_ui(self) -> None:
        """初始化 UI。"""
        layout = QVBoxLayout(self)

        # 创建 matplotlib Figure 和 Canvas
        self._fig = Figure(figsize=(8, 6))
        self._canvas = FigureCanvasQTAgg(self._fig)
        self._canvas.setSizePolicy(
            QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Expanding
        )

        # 创建 axes：上下排列，共享 x 轴
        self._ax_mag = self._fig.add_subplot(211)
        self._ax_phase = self._fig.add_subplot(212, sharex=self._ax_mag)

        # 设置标签
        self._ax_mag.set_ylabel("Magnitude (dB)")
        self._ax_mag.set_xlabel("Frequency (Hz)")
        self._ax_phase.set_ylabel("Phase (deg)")
        self._ax_phase.set_xlabel("Frequency (Hz)")

        self._fig.tight_layout()
        self._fig.subplots_adjust(hspace=0.3)

        layout.addWidget(self._canvas)

    def plot(self, result: BodeResult) -> None:
        """绘制单个 Bode 图。

        Args:
            result: BodeResult 对象。
        """
        self._clear_axes()
        self._ax_mag.clear()
        self._ax_phase.clear()

        self._ax_mag.set_ylabel("Magnitude (dB)")
        self._ax_phase.set_ylabel("Phase (deg)")
        self._ax_phase.set_xlabel("Frequency (Hz)")

        # 绘制开环幅值和相位
        self._ax_mag.semilogx(result.freq, result.mag_open, "b-", label="Open-loop")
        self._ax_phase.semilogx(result.freq, result.phase_open, "b--")

        # 绘制闭环幅值和相位
        self._ax_mag.semilogx(result.freq, result.mag_closed, "r-", label="Closed-loop")
        self._ax_phase.semilogx(result.freq, result.phase_closed, "r--")

        # 穿越频率标记
        if not (result.crossover_freq != result.crossover_freq):  # nan check
            self._ax_mag.axvline(
                result.crossover_freq, color="c", linestyle="--", alpha=0.7
            )
            self._ax_phase.axvline(
                result.crossover_freq, color="c", linestyle="--", alpha=0.7
            )

        # 裕量标注
        if not (result.gain_margin != result.gain_margin):  # nan check
            self._ax_mag.annotate(
                f"GM: {result.gain_margin:.1f} dB",
                xy=(result.freq[-1], result.mag_open[-1]),
                xytext=(0.65, 0.85),
                textcoords="axes fraction",
                color="blue",
            )
        if not (result.phase_margin != result.phase_margin):  # nan check
            self._ax_phase.annotate(
                f"PM: {result.phase_margin:.1f} deg",
                xy=(result.freq[-1], result.phase_open[-1]),
                xytext=(0.65, 0.85),
                textcoords="axes fraction",
                color="blue",
            )

        self._ax_mag.legend(loc="best")
        self._ax_mag.grid(True, which="both", alpha=0.3)
        self._ax_phase.grid(True, which="both", alpha=0.3)

        self._canvas.draw()

    def add_model(self, config: dict) -> None:
        """添加对比模型（最多 3 个）。

        Args:
            config: 环路配置字典。

        Raises:
            RuntimeError: 当模型数量已达 3 个时。
        """
        if len(self._comparison_models) >= 3:
            raise RuntimeError("最多支持 3 个模型对比")

        self._comparison_models.append(config)
        # 后续在 plot_comparison 中统一绘制
        self._redraw_comparison()

    def model_count(self) -> int:
        """返回当前对比模型数量。

        Returns:
            模型数量。
        """
        return len(self._comparison_models)

    def clear_models(self) -> None:
        """清空所有对比模型。"""
        self._comparison_models.clear()
        self._clear_axes()

    def _clear_axes(self) -> None:
        """清空 axes。"""
        self._ax_mag.clear()
        self._ax_phase.clear()

    def _redraw_comparison(self) -> None:
        """重新绘制对比图。"""
        # 占位，后续通过 compare 模式触发
        pass
