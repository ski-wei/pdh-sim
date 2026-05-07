"""Bode 计算结果数据模型。"""

from typing import Any

from PySide6.QtCore import QAbstractTableModel, QModelIndex, Qt

from src.core._bode_analysis import BodeResult


class BodeResultModel(QAbstractTableModel):
    """BodeResult 表格模型。

    将 BodeResult 中的数值数据暴露为表格模型，供"导出数据"功能使用。

    Columns:
        0 - 频率 (Hz)
        1 - 开环幅值 (dB)
        2 - 开环相位 (deg)
        3 - 闭环幅值 (dB)
        4 - 闭环相位 (deg)
    """

    COL_HEADERS = [
        "频率 (Hz)",
        "开环幅值 (dB)",
        "开环相位 (deg)",
        "闭环幅值 (dB)",
        "闭环相位 (deg)",
    ]

    def __init__(self) -> None:
        """初始化模型。"""
        super().__init__()
        self._result: BodeResult | None = None

    def set_result(self, result: BodeResult) -> None:
        """设置 BodeResult 数据。

        Args:
            result: BodeResult 对象。
        """
        self.beginResetModel()
        self._result = result
        self.endResetModel()

    def clear(self) -> None:
        """清空数据。"""
        self.beginResetModel()
        self._result = None
        self.endResetModel()

    # ---- QAbstractTableModel 接口 ----

    def rowCount(self, parent: QModelIndex | None = None) -> int:
        """返回行数。"""
        if self._result is None:
            return 0
        return len(self._result.freq)

    def columnCount(self, parent: QModelIndex | None = None) -> int:
        """返回列数。"""
        return len(self.COL_HEADERS)

    def data(
        self, index: QModelIndex, role: int = Qt.ItemDataRole.DisplayRole
    ) -> Any:
        """返回指定单元格数据。"""
        if not index.isValid() or self._result is None:
            return None
        if role != Qt.ItemDataRole.DisplayRole:
            return None

        row = index.row()
        col = index.column()

        freq = self._result.freq[row]
        mag_open = self._result.mag_open[row]
        phase_open = self._result.phase_open[row]
        mag_closed = self._result.mag_closed[row]
        phase_closed = self._result.phase_closed[row]

        values = [freq, mag_open, phase_open, mag_closed, phase_closed]
        return values[col]

    def headerData(
        self,
        section: int,
        orientation: Qt.Orientation,
        role: int = Qt.ItemDataRole.DisplayRole,
    ) -> Any:
        """返回表头数据。"""
        if role == Qt.ItemDataRole.DisplayRole and orientation == Qt.Orientation.Horizontal:
            return self.COL_HEADERS[section]
        return None
