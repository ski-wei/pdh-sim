"""噪声分析控件。"""

from typing import Any

from PySide6.QtCore import Signal
from PySide6.QtWidgets import (
    QComboBox,
    QDoubleSpinBox,
    QFormLayout,
    QHBoxLayout,
    QListWidget,
    QListWidgetItem,
    QPushButton,
    QVBoxLayout,
    QWidget,
)


class NoiseAnalysisWidget(QWidget):
    """噪声注入与传递分析控件。

    允许用户添加、配置和移除噪声源，
    并在运行噪声分析后显示传递结果图表。

    Signals:
        noise_sources_changed: 噪声源列表变更时发出。
        analysis_requested: 用户请求运行噪声分析时发出。
    """

    noise_sources_changed = Signal(list)
    analysis_requested = Signal()

    def __init__(self) -> None:
        """初始化控件。"""
        super().__init__()
        self._noise_sources: list[dict[str, Any]] = []
        self._init_ui()

    def _init_ui(self) -> None:
        """初始化 UI。"""
        layout = QVBoxLayout(self)

        # 噪声源列表
        list_group = QWidget()
        list_layout = QVBoxLayout(list_group)

        self._noise_list = QListWidget()
        list_layout.addWidget(self._noise_list)

        # 添加/移除按钮
        btn_layout = QHBoxLayout()
        add_btn = QPushButton("+ 添加")
        add_btn.clicked.connect(self._on_add_noise)
        remove_btn = QPushButton("- 移除")
        remove_btn.clicked.connect(self._on_remove_noise)
        btn_layout.addWidget(add_btn)
        btn_layout.addWidget(remove_btn)
        list_layout.addLayout(btn_layout)

        layout.addWidget(list_group, stretch=1)

        # 运行按钮
        run_btn = QPushButton("运行噪声分析")
        run_btn.clicked.connect(self.analysis_requested.emit)
        layout.addWidget(run_btn)

    def _on_add_noise(self) -> None:
        """添加噪声源。"""
        # 弹出简单对话框或直接添加默认项
        # 这里添加一个默认白噪声
        source = {
            "name": f"Noise {len(self._noise_sources) + 1}",
            "noise_type": "white_noise",
            "location": "laser",
            "amplitude": 1e-6,
            "params": {},
        }
        self._noise_sources.append(source)
        self._rebuild_list()

    def _on_remove_noise(self) -> None:
        """移除选中的噪声源。"""
        row = self._noise_list.currentRow()
        if row >= 0 and row < len(self._noise_sources):
            self._noise_sources.pop(row)
            self._rebuild_list()

    def _rebuild_list(self) -> None:
        """重新构建噪声源列表。"""
        self._noise_list.clear()
        for src in self._noise_sources:
            item_text = f"{src['name']} @ {src['location']} [{src['noise_type']}] - {src['amplitude']:.1e}"
            self._noise_list.addItem(item_text)

    def get_noise_sources(self) -> list[dict[str, Any]]:
        """返回当前噪声源列表。

        Returns:
            噪声源字典列表。
        """
        return self._noise_sources.copy()
