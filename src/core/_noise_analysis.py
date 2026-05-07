"""噪声传递分析模块。"""

from dataclasses import dataclass, field

import numpy as np

import control


@dataclass
class NoiseSource:
    """噪声源描述。

    Attributes:
        name: 噪声源名称。
        noise_type: 噪声类型 (
            "white_noise", "flicker_noise", "shot_noise",
            "thermal_noise", "laser_noise"
        )。
        location: 注入位置 ("laser" | "detector" | "controller" | "output")。
        amplitude: 噪声强度 (Hz/√Hz)。
        params: 类型特定参数字典，如 {"alpha": 1.0} 用于 flicker_noise。
    """

    name: str
    noise_type: str
    location: str
    amplitude: float
    params: dict = field(default_factory=dict)


@dataclass
class NoiseResult:
    """噪声传递分析结果。

    Attributes:
        freq: 频率数组 (Hz)。
        total_noise: 总等效噪声谱密度 (Hz/√Hz)。
        sources: 各噪声源的贡献字典，key 为噪声源名称。
    """

    freq: np.ndarray
    total_noise: np.ndarray
    sources: dict[str, np.ndarray]


class NoiseAnalyzer:
    """噪声传递分析器。

    支持在环路任意节点注入特定类型噪声，追踪噪声传递至输出的过程。
    所有噪声单位统一使用 Hz/√Hz。
    """

    # 噪声 PSD 生成函数
    _NOISE_GENERATORS = {
        "white_noise": lambda f, amp, _: np.full_like(f, amp, dtype=float),
        "flicker_noise": lambda f, amp, p: amp * (f / p.get("ref_freq", 1.0)) ** (-p.get("alpha", 1.0)),
        "shot_noise": lambda f, amp, _: np.full_like(f, amp, dtype=float),
        "thermal_noise": lambda f, amp, _: np.full_like(f, amp, dtype=float),
        "laser_noise": lambda f, amp, p: amp * (f / p.get("ref_freq", 1e6)) ** p.get("exponent", -0.5),
    }

    def inject_noise(
        self,
        tf_open: control.TransferFunction,
        noise_sources: list[NoiseSource],
        freq_range: tuple[float, float] = (1e0, 5e6),
        num_points: int = 500,
    ) -> NoiseResult:
        """计算各噪声源在环路中的传递。

        Args:
            tf_open: 开环传递函数。
            noise_sources: 噪声源列表。
            freq_range: 频率范围 (Hz)，默认 (1e0, 5e6)。
            num_points: 对数等间距采样点数，默认 500。

        Returns:
            NoiseResult 对象。
        """
        freq = np.logspace(
            np.log10(freq_range[0]), np.log10(freq_range[1]), num_points
        )
        omega = 2 * np.pi * freq

        # 计算闭环传递函数（负反馈）
        tf_closed = tf_open / (1 + tf_open)

        # 噪声传递函数（从各注入位置到输出）
        # 输出位置即误差信号处，传递函数为 1/(1+G)
        # 其他位置根据环路结构确定
        location_tf_map = {
            "laser": tf_open * tf_closed,      # 激光器噪声经开环和闭环传递
            "detector": tf_closed,              # 鉴频噪声直接到输出
            "controller": tf_closed,            # 控制器噪声直接到输出
            "output": tf_closed,                # 输出噪声即为闭环响应
        }

        total_noise = np.zeros_like(freq)
        sources_dict: dict[str, np.ndarray] = {}

        for ns in noise_sources:
            # 生成噪声 PSD
            gen = self._NOISE_GENERATORS.get(ns.noise_type)
            if gen is None:
                raise ValueError(f"Unknown noise type: {ns.noise_type!r}")
            noise_psd = gen(freq, ns.amplitude, ns.params)

            # 获取注入位置到输出的传递函数
            tf_to_output = location_tf_map.get(ns.location)
            if tf_to_output is None:
                raise ValueError(f"Unknown noise location: {ns.location!r}")

            # 在频率点求取传递函数响应（幅值）
            gain = np.array([np.abs(control.evalfr(tf_to_output, w)) for w in omega])

            # 噪声传递 = 噪声 PSD × 传递增益
            noise_at_output = noise_psd * gain
            sources_dict[ns.name] = noise_at_output
            total_noise += noise_at_output ** 2

        total_noise = np.sqrt(total_noise)

        return NoiseResult(freq=freq, total_noise=total_noise, sources=sources_dict)

    def plot_noise(
        self,
        result: NoiseResult,
        ax,
    ) -> None:
        """绘制噪声传递图（对数-对数坐标）。

        Args:
            result: NoiseResult 对象。
            ax: matplotlib axes。
        """
        ax.set_xscale("log")
        ax.set_yscale("log")
        ax.set_xlabel("Frequency (Hz)")
        ax.set_ylabel("Noise (Hz/√Hz)")

        # 绘制各噪声源贡献
        colors = ["#1f77b4", "#ff7f0e", "#2ca02c", "#d62728", "#9467bd"]
        for i, (name, noise) in enumerate(result.sources.items()):
            color = colors[i % len(colors)]
            ax.loglog(result.freq, noise, linestyle="-", color=color, label=name)

        # 绘制总噪声
        ax.loglog(
            result.freq, result.total_noise,
            linestyle="-", color="black", linewidth=2, label="Total"
        )
        ax.legend(loc="best")
