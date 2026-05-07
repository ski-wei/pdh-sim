"""Bode 图分析模块。"""

from dataclasses import dataclass, field

import numpy as np

import control


@dataclass
class BodeResult:
    """单次 Bode 图计算结果。

    Attributes:
        name: 模型名称（用于对比模式标识）。
        freq: 频率数组 (Hz)。
        mag_open: 开环幅值 (dB)。
        phase_open: 开环相位 (deg)。
        mag_closed: 闭环幅值 (dB)。
        phase_closed: 闭环相位 (deg)。
        gain_margin: 增益裕量 (dB)。
        phase_margin: 相位裕量 (deg)。
        crossover_freq: 穿越频率 (Hz)。
    """

    name: str
    freq: np.ndarray
    mag_open: np.ndarray
    phase_open: np.ndarray
    mag_closed: np.ndarray
    phase_closed: np.ndarray
    gain_margin: float
    phase_margin: float
    crossover_freq: float


@dataclass
class BodeComparisonResult:
    """多模型对比结果。

    Attributes:
        results: BodeResult 列表，最多 3 个元素。
    """

    results: list[BodeResult] = field(default_factory=list)


class BodeAnalyzer:
    """Bode 图分析器。

    负责计算开环/闭环频率响应，提取裕量信息。
    """

    def analyze(
        self,
        tf_open: control.TransferFunction,
        tf_closed: control.TransferFunction,
        freq_range: tuple[float, float] = (1e0, 5e6),
        num_points: int = 500,
        name: str = "Model",
    ) -> BodeResult:
        """计算并返回 Bode 图数据。

        Args:
            tf_open: 开环传递函数。
            tf_closed: 闭环传递函数。
            freq_range: 频率范围 (Hz)，默认 (1e0, 5e6)。
            num_points: 对数等间距采样点数，默认 500。
            name: 模型名称。

        Returns:
            BodeResult 对象。
        """
        freq = np.logspace(
            np.log10(freq_range[0]), np.log10(freq_range[1]), num_points
        )

        # 计算开环频率响应
        omega = 2 * np.pi * freq
        _, open_mag, open_phase = control.bode(
            tf_open, omega=omega, plot=False, silent=True
        )

        # 计算闭环频率响应
        _, closed_mag, closed_phase = control.bode(
            tf_closed, omega=omega, plot=False, silent=True
        )

        # 转换为 dB 和度
        open_mag_db = 20 * np.log10(np.abs(open_mag))
        open_phase_deg = np.angle(open_phase, deg=True)
        closed_mag_db = 20 * np.log10(np.abs(closed_mag))
        closed_phase_deg = np.angle(closed_phase, deg=True)

        # 计算裕量
        try:
            gm, pm, _, _ = control.margin(tf_open)
        except ValueError:
            gm, pm = float("nan"), float("nan")

        # 穿越频率（开环增益为 0 dB 的位置）
        crossover_idx = np.argmin(np.abs(open_mag_db))
        crossover_freq_val = freq[crossover_idx]

        return BodeResult(
            name=name,
            freq=freq,
            mag_open=open_mag_db,
            phase_open=open_phase_deg,
            mag_closed=closed_mag_db,
            phase_closed=closed_phase_deg,
            gain_margin=float(gm) if not np.isinf(gm) else float("nan"),
            phase_margin=float(pm) if not np.isinf(pm) else float("nan"),
            crossover_freq=float(crossover_freq_val),
        )

    def compare(
        self,
        tf_open_list: list[control.TransferFunction],
        tf_closed_list: list[control.TransferFunction],
        freq_range: tuple[float, float] = (1e0, 5e6),
        num_points: int = 500,
        names: list[str] | None = None,
    ) -> BodeComparisonResult:
        """对比分析多个模型（最多 3 个）。

        Args:
            tf_open_list: 开环传递函数列表。
            tf_closed_list: 闭环传递函数列表。
            freq_range: 频率范围。
            num_points: 采样点数。
            names: 模型名称列表，默认 ["Model 1", "Model 2", ...]。

        Returns:
            BodeComparisonResult 对象。

        Raises:
            ValueError: 当列表长度超过 3 时。
        """
        if len(tf_open_list) > 3:
            raise ValueError("最多支持 3 个模型对比")

        if names is None:
            names = [f"Model {i+1}" for i in range(len(tf_open_list))]

        results = []
        for i, (tf_open, tf_closed) in enumerate(zip(tf_open_list, tf_closed_list)):
            r = self.analyze(
                tf_open, tf_closed, freq_range, num_points, names[i]
            )
            results.append(r)

        return BodeComparisonResult(results=results)

    def plot(
        self,
        result: BodeResult,
        ax_mag,
        ax_phase,
    ) -> None:
        """将单个 BodeResult 绘制到 matplotlib axes 上。

        Args:
            result: BodeResult 对象。
            ax_mag: 幅值图 axes。
            ax_phase: 相位图 axes。
        """
        ax_mag.semilogx(result.freq, result.mag_open, "b-", label=result.name)
        ax_phase.semilogx(result.freq, result.phase_open, "b--")

        # 穿越频率标记
        if not np.isnan(result.crossover_freq):
            ax_mag.axvline(
                result.crossover_freq, color="c", linestyle="--", alpha=0.7
            )

        # 裕量标注
        if not np.isnan(result.gain_margin):
            ax_mag.annotate(
                f"GM: {result.gain_margin:.1f} dB",
                xy=(result.freq[-1], result.mag_open[-1]),
                xytext=(0.7, 0.85),
                textcoords="axes fraction",
                color="blue",
            )
        if not np.isnan(result.phase_margin):
            ax_phase.annotate(
                f"PM: {result.phase_margin:.1f}°",
                xy=(result.freq[-1], result.phase_open[-1]),
                xytext=(0.7, 0.85),
                textcoords="axes fraction",
                color="blue",
            )

    def plot_comparison(
        self,
        comparison: BodeComparisonResult,
        ax_mag,
        ax_phase,
    ) -> None:
        """将多模型对比结果绘制到同一张图上。

        Args:
            comparison: BodeComparisonResult 对象。
            ax_mag: 幅值图 axes。
            ax_phase: 相位图 axes。
        """
        colors = ["#1f77b4", "#ff7f0e", "#2ca02c"]

        for i, result in enumerate(comparison.results):
            color = colors[i % len(colors)]
            ax_mag.semilogx(
                result.freq, result.mag_open, linestyle="-",
                color=color, label=result.name
            )
            ax_phase.semilogx(
                result.freq, result.phase_open, linestyle="--",
                color=color
            )

        ax_mag.legend(loc="best")
