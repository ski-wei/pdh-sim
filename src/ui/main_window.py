"""主窗口。"""

from PySide6.QtCore import Qt, Signal
from PySide6.QtWidgets import (
    QCheckBox,
    QComboBox,
    QDoubleSpinBox,
    QFileDialog,
    QGridLayout,
    QGroupBox,
    QHBoxLayout,
    QLabel,
    QLineEdit,
    QListWidget,
    QMainWindow,
    QMessageBox,
    QPushButton,
    QSpinBox,
    QTabWidget,
    QToolBar,
    QVBoxLayout,
    QWidget,
)

from src.core import (
    BodeAnalyzer,
    BodeResult,
    FrequencyDetector,
    LaserModulator,
    LoopBuilder,
    ServoController,
    get_default_config,
    load_loop_config,
    save_loop_config,
)
from src.model import BodeResultModel, LoopParamsModel
from src.ui._bode_plot_widget import BodePlotWidget
from src.ui._dialogs import SaveLoadDialog
from src.ui._noise_widget import NoiseAnalysisWidget
from src.ui._transfer_function_widget import TransferFunctionEditor


class MainWindow(QMainWindow):
    """PDH-sim 主窗口。

    采用左侧导航 + 右侧堆叠面板布局。
    菜单栏、工具栏、状态栏齐全。
    """

    # 信号：参数变更
    params_changed = Signal(dict)

    def __init__(self) -> None:
        """初始化主窗口。"""
        super().__init__()
        self.setWindowTitle("PDH-sim — 环路计算及仿真工具")
        self.setMinimumSize(1200, 800)

        # ---- 核心组件 ----
        self._laser = LaserModulator()
        self._detector = FrequencyDetector()
        self._controller = ServoController()
        self._builder = LoopBuilder(
            self._laser, self._detector, self._controller
        )
        self._analyzer = BodeAnalyzer()

        # ---- 当前参数 ----
        self._current_config = get_default_config()
        self._current_result: BodeResult | None = None

        # ---- 模型 ----
        self._loop_params_model = LoopParamsModel()
        self._bode_result_model = BodeResultModel()

        self._init_ui()
        self._init_menu()
        self._init_toolbar()
        self._connect_signals()
        self._apply_config(self._current_config)

    # ---- UI 初始化 ----

    def _init_ui(self) -> None:
        """初始化 UI 布局。"""
        central = QWidget()
        self.setCentralWidget(central)

        main_layout = QHBoxLayout(central)
        main_layout.setStretchFactor(self._init_left_panel(), 1)
        main_layout.addWidget(self._init_right_panel(), 3)

    def _init_left_panel(self) -> QWidget:
        """初始化左侧导航面板。"""
        panel = QWidget()
        layout = QVBoxLayout(panel)

        # 环路组件选择组
        group = QGroupBox("环路组件")
        group_layout = QVBoxLayout(group)

        self._component_combo = QComboBox()
        self._component_combo.addItems([
            "激光器调制 (Laser)",
            "鉴频模块 (Detector)",
            "伺服控制器 (Controller)",
        ])
        group_layout.addWidget(QLabel("选择组件:"))
        group_layout.addWidget(self._component_combo)

        # 传递函数编辑器
        self._tf_editor = TransferFunctionEditor()
        group_layout.addWidget(self._tf_editor, stretch=1)

        # 加载示例按钮
        load_btn = QPushButton("加载示例数据")
        load_btn.clicked.connect(self._on_load_example)
        group_layout.addWidget(load_btn)

        layout.addWidget(group, stretch=1)
        return panel

    def _init_right_panel(self) -> QTabWidget:
        """初始化右侧 Tab 面板。"""
        tabs = QTabWidget()

        # Tab 0: Bode 图
        bode_tab = QWidget()
        bode_layout = QVBoxLayout(bode_tab)

        # 对比模式控制
        comparison_bar = QHBoxLayout()
        self._compare_checkbox = QCheckBox("启用对比模式")
        self._compare_checkbox.toggled.connect(self._on_compare_toggled)
        comparison_bar.addWidget(self._compare_checkbox)

        self._add_model_btn = QPushButton("添加模型")
        self._add_model_btn.setEnabled(False)
        self._add_model_btn.clicked.connect(self._on_add_model)
        comparison_bar.addWidget(self._add_model_btn)

        comparison_bar.addStretch()
        bode_layout.addLayout(comparison_bar)

        # Bode 图控件
        self._bode_widget = BodePlotWidget()
        bode_layout.addWidget(self._bode_widget, stretch=1)

        # Tab 1: 噪声分析
        noise_tab = QWidget()
        noise_layout = QVBoxLayout(noise_tab)
        self._noise_widget = NoiseAnalysisWidget()
        noise_layout.addWidget(self._noise_widget)

        # Tab 2: 参数详情
        params_tab = QWidget()
        params_layout = QVBoxLayout(params_tab)
        from PySide6.QtWidgets import QTableView
        table_view = QTableView()
        table_view.setModel(self._loop_params_model)
        table_view.resizeColumnsToContents()
        params_layout.addWidget(table_view)

        tabs.addTab(bode_tab, "Bode 图")
        tabs.addTab(noise_tab, "噪声分析")
        tabs.addTab(params_tab, "参数详情")

        self._right_tabs = tabs
        return tabs

    def _init_menu(self) -> None:
        """初始化菜单栏。"""
        menubar = self.menuBar()

        # 文件菜单
        file_menu = menubar.addMenu("文件")
        file_menu.addAction("新建", self._on_new)
        file_menu.addAction("打开...", self._on_open)
        file_menu.addAction("保存...", self._on_save)
        file_menu.addSeparator()
        file_menu.addAction("退出", self.close)

        # 环路菜单
        loop_menu = menubar.addMenu("环路")
        loop_menu.addAction("加载示例数据", self._on_load_example)
        loop_menu.addAction("重置为默认", self._on_reset)

        # 分析菜单
        analysis_menu = menubar.addMenu("分析")
        analysis_menu.addAction("计算 Bode 图", self._on_calculate_bode)
        analysis_menu.addAction("噪声分析", self._on_calculate_noise)

        # 帮助菜单
        help_menu = menubar.addMenu("帮助")
        help_menu.addAction("关于", self._on_about)

    def _init_toolbar(self) -> None:
        """初始化工具栏。"""
        toolbar = QToolBar("主工具栏")
        self.addToolBar(toolbar)

        toolbar.addAction("新建", self._on_new)
        toolbar.addAction("打开", self._on_open)
        toolbar.addAction("保存", self._on_save)
        toolbar.addSeparator()
        toolbar.addAction("计算 Bode", self._on_calculate_bode)
        toolbar.addAction("噪声分析", self._on_calculate_noise)

    # ---- 信号连接 ----

    def _connect_signals(self) -> None:
        """连接信号槽。"""
        self._tf_editor.params_changed.connect(self._on_params_changed)
        self._tf_editor.calculation_requested.connect(self._on_calculate_bode)

    # ---- 动作处理 ----

    def _on_new(self) -> None:
        """新建项目。"""
        self._current_config = get_default_config()
        self._apply_config(self._current_config)

    def _on_open(self) -> None:
        """打开文件。"""
        path, _ = QFileDialog.getOpenFileName(
            self, "打开环路配置", "", "PDH Loop Files (*.pdhloop);;All Files (*)"
        )
        if path:
            from pathlib import Path
            try:
                config = load_loop_config(Path(path))
                self._current_config = config
                self._apply_config(config)
            except Exception as e:
                QMessageBox.critical(self, "错误", f"加载失败: {e}")

    def _on_save(self) -> None:
        """保存文件。"""
        path, _ = QFileDialog.getSaveFileName(
            self, "保存环路配置", "", "PDH Loop Files (*.pdhloop);;All Files (*)"
        )
        if path:
            from pathlib import Path
            try:
                self._current_config = self._collect_current_config()
                save_loop_config(self._current_config, Path(path))
                QMessageBox.information(self, "成功", "保存成功")
            except Exception as e:
                QMessageBox.critical(self, "错误", f"保存失败: {e}")

    def _on_load_example(self) -> None:
        """加载示例数据。"""
        self._current_config = get_default_config()
        self._apply_config(self._current_config)
        self._right_tabs.setCurrentIndex(0)  # 切换到 Bode 图 Tab
        self._on_calculate_bode()

    def _on_reset(self) -> None:
        """重置为默认配置。"""
        self._on_load_example()

    def _on_calculate_bode(self) -> None:
        """计算 Bode 图。"""
        try:
            laser_params = self._current_config["loop"]["laser"]
            detector_params = self._current_config["loop"]["detector"]
            controller_params = self._current_config["loop"]["controller"]

            tf_open = self._builder.build_open_loop_with_params(
                laser_params, detector_params, controller_params
            )
            tf_closed = self._builder.build_closed_loop(tf_open)

            freq_range = tuple(self._current_config["analysis"]["freq_range"])
            num_points = self._current_config["analysis"]["num_points"]

            result = self._analyzer.analyze(
                tf_open, tf_closed, freq_range, num_points,
                name=self._current_config["loop"].get("name", "Model")
            )

            self._current_result = result
            self._bode_result_model.set_result(result)
            self._bode_widget.plot(result)

            # 更新状态栏
            self._update_status_bar(result)

        except Exception as e:
            QMessageBox.critical(self, "计算错误", f"Bode 图计算失败:\n{e}")

    def _on_calculate_noise(self) -> None:
        """计算噪声分析。"""
        # 噪声分析逻辑（待扩展）
        pass

    def _on_compare_toggled(self, checked: bool) -> None:
        """对比模式开关。"""
        self._add_model_btn.setEnabled(checked)

    def _on_add_model(self) -> None:
        """添加对比模型。"""
        # 最多 3 个模型
        if self._bode_widget.model_count() >= 3:
            QMessageBox.information(self, "提示", "最多支持 3 个模型对比")
            return

        path, _ = QFileDialog.getOpenFileName(
            self, "选择要对比的模型", "", "PDH Loop Files (*.pdhloop);;All Files (*)"
        )
        if path:
            from pathlib import Path
            try:
                config = load_loop_config(Path(path))
                self._bode_widget.add_model(config)
            except Exception as e:
                QMessageBox.critical(self, "错误", f"加载失败: {e}")

    def _on_params_changed(self, params: dict) -> None:
        """参数变更处理。"""
        comp_name = self._component_combo.currentText()
        if "Laser" in comp_name:
            self._current_config["loop"]["laser"].update(params)
        elif "Detector" in comp_name:
            self._current_config["loop"]["detector"].update(params)
        elif "Controller" in comp_name:
            self._current_config["loop"]["controller"].update(params)

    def _on_about(self) -> None:
        """关于对话框。"""
        QMessageBox.about(
            self, "关于 PDH-sim",
            "PDH-sim\nPDH环路计算及仿真工具\n\n"
            "版本 0.1.0\n\n面向光学/量子实验研究者的桌面工具。"
        )

    # ---- 辅助方法 ----

    def _apply_config(self, config: dict) -> None:
        """将配置应用到 UI。"""
        self._current_config = config

        # 更新参数模型
        loop = config.get("loop", {})
        laser_params = loop.get("laser", {})
        detector_params = loop.get("detector", {})
        controller_params = loop.get("controller", {})
        self._loop_params_model.set_params(
            laser_params, detector_params, controller_params
        )

        # 更新传递函数编辑器
        self._tf_editor.set_params(
            laser_params, detector_params, controller_params
        )

    def _collect_current_config(self) -> dict:
        """从 UI 收集当前配置。"""
        return self._current_config

    def _update_status_bar(self, result: BodeResult) -> None:
        """更新状态栏。"""
        gm = result.gain_margin
        pm = result.phase_margin
        gm_str = f"{gm:.1f}" if not (gm != gm) else "N/A"  # nan check
        pm_str = f"{pm:.1f}" if not (pm != pm) else "N/A"
        self.statusBar().showMessage(
            f"环路状态: 就绪 | 增益裕量: {gm_str} dB | 相位裕量: {pm_str} deg"
        )
