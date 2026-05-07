"""环路参数数据模型。"""

from typing import Any

from PySide6.QtCore import QAbstractTableModel, QModelIndex, Qt


class LoopParamsModel(QAbstractTableModel):
    """环路三部分参数的表格模型。

    用于右侧"参数详情" Tab 的展示和编辑。
    内部维护参数字典，按组件名（laser / detector / controller）组织。

    Columns:
        0 - 组件
        1 - 参数名
        2 - 当前值
        3 - 单位
        4 - 默认值

    Example:
        >>> model = LoopParamsModel()
        >>> model.set_params(laser_params, detector_params, controller_params)
    """

    COL_HEADERS = ["组件", "参数名", "当前值", "单位", "默认值"]

    def __init__(self) -> None:
        """初始化模型。"""
        super().__init__()
        self._params: dict[str, dict[str, Any]] = {
            "laser": {},
            "detector": {},
            "controller": {},
        }
        # 扁平化的表格数据: list of (component, key, value, unit, default)
        self._table_data: list[list[Any]] = []

    def set_params(
        self,
        laser_params: dict[str, Any],
        detector_params: dict[str, Any],
        controller_params: dict[str, Any],
    ) -> None:
        """设置各组件参数。

        Args:
            laser_params: 激光器调制参数。
            detector_params: 鉴频模块参数。
            controller_params: 伺服控制器参数。
        """
        self.beginResetModel()
        self._params["laser"] = laser_params
        self._params["detector"] = detector_params
        self._params["controller"] = controller_params
        self._rebuild_table()
        self.endResetModel()

    def get_params(self) -> dict[str, dict[str, Any]]:
        """返回当前参数字典。

        Returns:
            参数字典。
        """
        return self._params

    def _rebuild_table(self) -> None:
        """从 _params 重建扁平化表格数据。"""
        self._table_data.clear()

        # 各组件参数的中英文映射及单位
        component_info = {
            "laser": {
                "label": "激光器调制",
                "keys": {
                    "type": ("类型", ""),
                    "modv": ("调制灵敏度", "MHz/V"),
                    "bandwidth": ("调制带宽", "Hz"),
                    "delay": ("调制延迟", "s"),
                },
            },
            "detector": {
                "label": "鉴频模块",
                "keys": {
                    "dc_gain": ("直流增益", ""),
                    "cavity_linewidth": ("F-P腔线宽", "Hz"),
                    "delay": ("等效延迟", "s"),
                },
            },
            "controller": {
                "label": "伺服控制器",
                "keys": {
                    "type": ("类型", ""),
                    "gain": ("直流增益", ""),
                    "zero_freq": ("零点频率", "Hz"),
                    "pole_freq": ("极点频率", "Hz"),
                },
            },
        }

        for comp_key, comp_info in component_info.items():
            params = self._params.get(comp_key, {})
            defaults = self._get_default_params(comp_key)
            for key, (label, unit) in comp_info["keys"].items():
                value = params.get(key, "")
                default = defaults.get(key, "")
                self._table_data.append([
                    comp_info["label"], label, value, unit, default
                ])

    def _get_default_params(self, comp_key: str) -> dict[str, Any]:
        """获取指定组件的默认参数。"""
        from src.core import (
            LaserModulator,
            FrequencyDetector,
            ServoController,
        )
        if comp_key == "laser":
            return LaserModulator().default_params()
        elif comp_key == "detector":
            return FrequencyDetector().default_params()
        elif comp_key == "controller":
            return ServoController().default_params()
        return {}

    # ---- QAbstractTableModel 接口 ----

    def rowCount(self, parent: QModelIndex | None = None) -> int:
        """返回行数。"""
        return len(self._table_data)

    def columnCount(self, parent: QModelIndex | None = None) -> int:
        """返回列数。"""
        return len(self.COL_HEADERS)

    def data(
        self, index: QModelIndex, role: int = Qt.ItemDataRole.DisplayRole
    ) -> Any:
        """返回指定单元格数据。"""
        if not index.isValid():
            return None
        if role == Qt.ItemDataRole.DisplayRole or role == Qt.ItemDataRole.EditRole:
            return self._table_data[index.row()][index.column()]
        return None

    def headerData(
        self, section: int, orientation: Qt.Orientation, role: int = Qt.ItemDataRole.DisplayRole
    ) -> Any:
        """返回表头数据。"""
        if role == Qt.ItemDataRole.DisplayRole and orientation == Qt.Orientation.Horizontal:
            return self.COL_HEADERS[section]
        return None

    def flags(self, index: QModelIndex) -> Qt.ItemFlag:
        """返回单元格标志。"""
        if not index.isValid():
            return Qt.ItemFlag.NoItemFlags
        # 第 2 列（当前值）可编辑
        if index.column() == 2:
            return Qt.ItemFlag.ItemIsEnabled | Qt.ItemFlag.ItemIsEditable
        return Qt.ItemFlag.ItemIsEnabled

    def setData(
        self, index: QModelIndex, value: Any, role: int = Qt.ItemDataRole.EditRole
    ) -> bool:
        """设置单元格数据。"""
        if not index.isValid() or role != Qt.ItemDataRole.EditRole:
            return False
        if index.column() != 2:
            return False

        row = index.row()
        comp_label = self._table_data[row][0]
        param_label = self._table_data[row][1]

        # 找到对应的组件 key
        comp_key_map = {
            "激光器调制": "laser",
            "鉴频模块": "detector",
            "伺服控制器": "controller",
        }
        comp_key = comp_key_map.get(comp_label)
        if comp_key is None:
            return False

        # 找到对应的参数字段名
        param_key_map = {
            "激光器调制": {
                "类型": "type",
                "调制灵敏度": "modv",
                "调制带宽": "bandwidth",
                "调制延迟": "delay",
            },
            "鉴频模块": {
                "直流增益": "dc_gain",
                "F-P腔线宽": "cavity_linewidth",
                "等效延迟": "delay",
            },
            "伺服控制器": {
                "类型": "type",
                "直流增益": "gain",
                "零点频率": "zero_freq",
                "极点频率": "pole_freq",
            },
        }
        param_key = param_key_map.get(comp_label, {}).get(param_label)
        if param_key is None:
            return False

        # 更新内存中的参数字典
        self._params[comp_key][param_key] = value
        self._table_data[row][2] = value
        self.dataChanged.emit(index, index, [role])
        return True
