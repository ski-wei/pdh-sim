"""参数序列化（YAML）模块。"""

from pathlib import Path

import yaml


DEFAULT_CONFIG = {
    "version": "1.0",
    "loop": {
        "name": "Default PDH Loop",
        "laser": {
            "type": "first_order",
            "modv": 1.0,      # MHz/V
            "bandwidth": 1e6,  # Hz
            "delay": 0.0,     # s
        },
        "detector": {
            "dc_gain": 1.0,
            "cavity_linewidth": 1e5,  # F-P 腔线宽 (Hz)
            "delay": 100e-9,           # 等效延迟 (s)，默认 100 ns
        },
        "controller": {
            "type": "pi",
            "gain": 1e4,
            "zero_freq": 1e3,   # Hz
            "pole_freq": 1e5,   # Hz
        },
    },
    "analysis": {
        "freq_range": [1e0, 5e6],
        "num_points": 500,
    },
    "noise_sources": [],
}


def save_loop_config(config: dict, path: Path) -> None:
    """保存环路配置到 YAML 文件。

    Args:
        config: 环路参数字典。
        path: 目标文件路径。

    Raises:
        OSError: 当文件写入失败时。
    """
    with open(path, "w", encoding="utf-8") as f:
        yaml.safe_dump(config, f, sort_keys=False)


def load_loop_config(path: Path) -> dict:
    """从 YAML 文件加载环路配置。

    Args:
        path: 源文件路径。

    Returns:
        环路参数字典。

    Raises:
        FileNotFoundError: 当文件不存在时。
        yaml.YAMLError: 当 YAML 解析失败时。
    """
    with open(path, "r", encoding="utf-8") as f:
        return yaml.safe_load(f)


def get_default_config() -> dict:
    """返回内置默认配置。

    Returns:
        默认环路参数字典（深拷贝）。
    """
    import copy
    return copy.deepcopy(DEFAULT_CONFIG)
