# PDH环路计算及仿真工具 — 代码设计文档

> 本文档为 PDH-sim 项目的详细代码设计说明，供审阅与讨论。确认后再生成代码。

---

## 1. 项目概述

### 1.1 背景与目标

本项目旨在构建一款面向光学/量子实验研究者的 **PDH（Pound-Drever-Hall）环路计算与仿真桌面工具**。用户可在图形界面上配置激光器调制、鉴频模块、伺服控制器三部分的传递函数参数，组合为完整环路模型，计算并可视化开环/闭环 Bode 图，以及噪声在环路中的传播特性。

### 1.2 核心功能清单

| 编号 | 功能 | 优先级 |
|------|------|--------|
| F1 | 环路三部分传递函数编辑（激光器调制、鉴频、伺服） | P0 |
| F2 | 默认示例数据一键加载 | P0 |
| F3 | 环路整体传递函数建模（python-control） | P0 |
| F4 | 开环 Bode 图计算与显示 | P0 |
| F5 | 闭环 Bode 图计算与显示 | P0 |
| F6 | 指定环节注入噪声，查看噪声传递图表 | P1 |
| F7 | 项目保存/加载（环路参数持久化） | P1 |
| F8 | 图表导出为 PNG/SVG | P2 |
| F9 | 多模型 Bode 图对比（最多 3 个模型同时比较） | P1 |

### 1.3 技术栈

| 类别 | 选型 | 说明 |
|------|------|------|
| GUI 框架 | PySide6 | 跨平台、原生体验 |
| 科学计算 | numpy, scipy | 数值计算基础 |
| 控制系统 | python-control | 传递函数建模、Bode图 |
| 绘图 | matplotlib (with Qt backend) | Bode图、噪声传递图 |
| 数据结构 | pandas | 参数配置表、结果数据 |
| 打包 | PyInstaller | 生成独立可执行文件 |

---

## 2. 系统架构

### 2.1 分层架构概览

```
┌─────────────────────────────────────────────┐
│                  UI Layer                    │
│  (src/ui/) — 窗口、对话框、控件布局           │
│  不含业务逻辑，仅负责展示与用户交互            │
└──────────────────┬──────────────────────────┘
                   │ 调用
                   ▼
┌─────────────────────────────────────────────┐
│               Model Layer                    │
│  (src/model/) — QAbstractTableModel 子类     │
│  解耦界面与业务状态，管理数据驱动展示          │
└──────────────────┬──────────────────────────┘
                   │ 调用
                   ▼
┌─────────────────────────────────────────────┐
│               Core Layer                     │
│  (src/core/) — 纯数据处理，与 Qt 完全解耦     │
│  传递函数构建、频率扫描、Bode计算、噪声分析    │
└─────────────────────────────────────────────┘
```

### 2.2 目录结构

```
PDH-sim/
├── AGENTS.md              # 项目规范
├── docs/
│   └── DESIGN.md          # 本文档
├── src/
│   ├── __init__.py
│   ├── core/              # 纯业务逻辑，禁引 Qt
│   │   ├── __init__.py
│   │   ├── _transfer_functions.py   # 传递函数基类/工厂
│   │   ├── _laser_modulator.py      # 激光器调制模块
│   │   ├── _frequency_detector.py   # 鉴频模块
│   │   ├── _servo_controller.py     # 伺服控制器模块
│   │   ├── _loop_builder.py         # 环路组装器
│   │   ├── _bode_analysis.py        # Bode图计算
│   │   ├── _noise_analysis.py       # 噪声传递分析
│   │   └── _config_io.py            # 参数序列化（YAML）
│   ├── ui/                # 视图层
│   │   ├── __init__.py
│   │   ├── main_window.py           # 主窗口
│   │   ├── _transfer_function_widget.py  # 传递函数参数编辑控件
│   │   ├── _bode_plot_widget.py     # Bode图显示控件（含对比模式）
│   │   ├── _noise_widget.py          # 噪声注入控件
│   │   └── _dialogs.py               # 保存/加载/关于对话框
│   └── model/             # 模型层
│       ├── __init__.py
│       ├── _loop_params_model.py     # 环路参数数据模型
│       └── _bode_result_model.py     # Bode计算结果模型
├── tests/                 # pytest测试，结构同src/
│   ├── core/
│   └── ui/
├── data/                  # 示例/测试数据
│   ├── default_loop.yaml  # 默认环路参数
│   └── sample_noise.csv
├── assets/                # 图标、Qt Designer .ui文件
│   └── icons/
├── scripts/               # 打包脚本
│   └── pyinstaller_spec.py
├── pyproject.toml
└── main.py                # 应用入口
```

---

## 3. 核心模块设计

### 3.1 传递函数抽象层 (`src/core/_transfer_functions.py`)

#### 设计目标
为三种环路组件（激光器调制、鉴频、伺服）提供统一的传递函数接口，并支持从参数字典构建实例。

#### 类/函数设计

```python
# 抽象基类
class TransferFunction(ABC):
    @property
    @abstractmethod
    def name(self) -> str: ...

    @abstractmethod
    def to_control_sys(self, params: dict) -> control.TransferFunction:
        """将用户参数转换为 python-control 传递函数对象"""
        ...

    @abstractmethod
    def default_params(self) -> dict:
        """返回默认参数"""
        ...

    @staticmethod
    def from_dict(data: dict) -> "TransferFunction":
        """工厂方法：从参数字典恢复实例"""
        ...

    def to_dict(self) -> dict:
        """序列化为字典（用于保存/加载）"""
        ...
```

#### 支持的传递函数类型

| 类型 | 说明 | python-control 实现 |
|------|------|-------------------|
| `zero` | 零阶（比例） | `control.tf([k], [1])` |
| `first_order` | 一阶低通 | `k / (1 + s/wc)` |
| `second_order` | 二阶系统（带阻尼） | 标准二阶传递函数 |
| `pure_integrator` | 纯积分器 | `k / s` |
| `pi` | PI控制器 | `kP + kI/s` |
| `pid` | PID控制器 | `kP + kI/s + kD*s` |
| `delay` | 时间延迟 | `exp(-s * tau)` Padé 近似，阶数固定为 [4/4] |

---

### 3.2 激光器调制模块 (`src/core/_laser_modulator.py`)

#### 物理背景
激光器调制部分将误差信号转换为激光器频率/相位调制的输出，典型模型包括调制灵敏度（MODV, MHz/V）和激光器动态响应（通常可建模为一阶或二阶系统）。

#### 类：`LaserModulator(TransferFunction)`

| 参数名 | 类型 | 默认值 | 说明 |
|--------|------|--------|------|
| `modv` | float | 1.0 | 调制灵敏度 (MHz/V) |
| `mod_type` | str | "first_order" | 调制响应类型 |
| `bandwidth` | float | 1e6 | 调制带宽 (Hz) |
| `delay` | float | 0.0 | 调制延迟 (s) |

#### to_control_sys 实现逻辑

```python
def to_control_sys(self, params: dict) -> control.TransferFunction:
    s = control.tf("s")
    modv = params["modv"] * 1e6  # MHz -> Hz
    mod_type = params["mod_type"]

    if mod_type == "first_order":
        wc = 2 * np.pi * params["bandwidth"]
        tf = modv / (1 + s / wc)
    elif mod_type == "delay":
        # Padé 近似，阶数固定为 [4/4]
        tf = modv * control.exp(-s * params["delay"])
    # ... 其他类型
    return tf
```

---

### 3.3 鉴频模块 (`src/core/_frequency_detector.py`)

#### 物理背景
鉴频模块将光电探测器检测到的光功率信号转换为误差信号。PDH方案中，这涉及边带与载波的相干检测。传递函数建模为一阶低通系统，其转折频率由 F-P 腔线宽决定，并串联一个固定延迟（可建模调制解调环路的等效时延）。

#### 类：`FrequencyDetector(TransferFunction)`

| 参数名 | 类型 | 默认值 | 说明 |
|--------|------|--------|------|
| `dc_gain` | float | 1.0 | 直流增益（归一化，无量纲） |
| `cavity_linewidth` | float | 1e5 | F-P 腔线宽 (Hz) |
| `delay` | float | 100e-9 | 等效延迟 (s)，默认 100 ns |

#### 传递函数形式

直流增益乘以一阶低通环节，再串联 Padé 近似延迟：

```
TF_detector(s) = dc_gain / (1 + s / (2π·cavity_linewidth)) × exp(-s · delay)
```

其中 `exp(-s·delay)` 使用 Padé [4/4] 近似实现。

#### to_control_sys 实现逻辑

```python
def to_control_sys(self, params: dict) -> control.TransferFunction:
    s = control.tf("s")
    dc_gain = params["dc_gain"]
    lw = params["cavity_linewidth"]  # F-P腔线宽 (Hz)
    delay = params["delay"]          # 等效延迟 (s)

    # 一阶低通环节（转折频率由腔线宽决定）
    wc = 2 * np.pi * lw
    tf_lowpass = dc_gain / (1 + s / wc)

    # Padé [4/4] 近似延迟
    tf_delay = control.exp(-s * delay)  # python-control 内置 Padé 近似

    return tf_lowpass * tf_delay
```

#### 特殊处理
- `dc_gain` 为用户可调的直流增益参数，用于标定鉴频模块的静态响应灵敏度。
- 相位误差通过环路整体相位裕量评估，不在传递函数中单独建模。

---

### 3.4 伺服控制器模块 (`src/core/_servo_controller.py`)

#### 物理背景
伺服控制器（也称补偿网络）是环路中用户最常调整的部分，用于整形环路开环传递函数以满足稳定性与性能要求。

#### 类：`ServoController(TransferFunction)`

| 参数名 | 类型 | 默认值 | 说明 |
|--------|------|--------|------|
| `servo_type` | str | "pi" | 控制器类型 |
| `gain` | float | 1e4 | 直流增益 |
| `zero_freq` | float | 1e3 | 零点频率 (Hz)，用于PI/PID |
| `pole_freq` | float | 1e5 | 极点频率 (Hz)，用于PID |
| `phase_margin` | float | 45.0 | 参考值（非直接参数，仅供UI参考） |

#### 支持的控制器类型
- `zero`: 纯比例增益
- `pi`: PI控制器，`K_P + K_I/s`
- `pid`: PID控制器，`K_P + K_I/s + K_D*s`
- `first_order`: 一阶低通形式的控制器
- `second_order`: 二阶有源滤波器形式

---

### 3.5 环路组装器 (`src/core/_loop_builder.py`)

#### 设计目标
将三个子模块的传递函数按 PDH 环路结构组合为完整的开环传递函数。

#### PDH 环路结构

```
误差信号 ──→ [伺服控制器] ──→ [激光器调制] ──→ 腔内相位
    ↑                                                │
    │                                                │
    └──────────────── [鉴频模块] ←─────────────────────┘
```

开环传递函数（负反馈约定）：
```
TF_open = TF_servo × TF_laser × TF_detector
```

#### 类：`LoopBuilder`

```python
class LoopBuilder:
    def __init__(
        self,
        laser: LaserModulator,
        detector: FrequencyDetector,
        controller: ServoController,
    ):
        self._laser = laser
        self._detector = detector
        self._controller = controller

    def build_open_loop(self) -> control.TransferFunction:
        """构建开环传递函数"""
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
        """使用指定参数构建开环传递函数（供多模型对比使用）"""
        tf_laser = self._laser.to_control_sys(laser_params)
        tf_det = self._detector.to_control_sys(detector_params)
        tf_ctrl = self._controller.to_control_sys(controller_params)
        return tf_ctrl * tf_laser * tf_det

    def build_closed_loop(
        self,
        tf_open: control.TransferFunction | None = None,
    ) -> control.TransferFunction:
        """构建闭环传递函数，负反馈: G/(1+G)"""
        if tf_open is None:
            tf_open = self.build_open_loop()
        return tf_open / (1 + tf_open)

    def get_loop_gain_margin(self) -> tuple[float, float]:
        """计算增益裕量和相位裕量"""
        tf_open = self.build_open_loop()
        gm, pm = control.margin(tf_open)
        return gm, pm
```

#### 关键设计决策
- **负反馈约定**：`G/(1+G)`，PDH 环路标准约定，文档与 UI 中明确标注。
- **频率扫描范围**：默认 `1e0` ~ `5e6` Hz（审阅确认），对数间距 500 点；支持用户配置。
- **Padé 延迟近似阶数**：统一使用 [4/4]，在 `_laser_modulator.py` 和 `_frequency_detector.py` 中均适用。
- **多模型对比**：通过 `build_open_loop_with_params()` 支持传入不同参数集分别计算传递函数，结果汇总至 `BodeAnalyzer` 进行对比绘制。

---

### 3.6 Bode 图分析 (`src/core/_bode_analysis.py`)

#### 类：`BodeAnalyzer`

```python
@dataclass
class BodeResult:
    """单次Bode图计算结果"""
    name: str                        # 模型名称（用于对比模式标识）
    freq: np.ndarray                 # 频率数组 (Hz)
    mag_open: np.ndarray             # 开环幅值 (dB)
    phase_open: np.ndarray           # 开环相位 (deg)
    mag_closed: np.ndarray           # 闭环幅值 (dB)
    phase_closed: np.ndarray         # 闭环相位 (deg)
    gain_margin: float               # 增益裕量 (dB)
    phase_margin: float              # 相位裕量 (deg)
    crossover_freq: float            # 穿越频率 (Hz)


@dataclass
class BodeComparisonResult:
    """多模型对比结果"""
    results: list[BodeResult]  # 最多3个 BodeResult


class BodeAnalyzer:
    def analyze(
        self,
        tf_open: control.TransferFunction,
        tf_closed: control.TransferFunction,
        freq_range: tuple[float, float] = (1e0, 5e6),
        num_points: int = 500,
        name: str = "Model",
    ) -> BodeResult:
        """计算并返回Bode图数据"""
        ...

    def compare(
        self,
        tf_open_list: list[control.TransferFunction],
        tf_closed_list: list[control.TransferFunction],
        freq_range: tuple[float, float] = (1e0, 5e6),
        num_points: int = 500,
        names: list[str] | None = None,
    ) -> BodeComparisonResult:
        """对比分析多个模型（最多3个）"""
        ...

    def plot(self, result: BodeResult, ax_mag, ax_phase) -> None:
        """将单个 BodeResult 绘制到 matplotlib axes 上"""
        ...

    def plot_comparison(
        self,
        comparison: BodeComparisonResult,
        ax_mag,
        ax_phase,
    ) -> None:
        """将多模型对比结果绘制到同一张图上"""
        ...
```

#### 计算流程
1. 使用 `control.bode()` 或手动 `control_freq_response()` 获取频率响应数据
2. 计算增益裕量/相位裕量（`control.margin()`）
3. 封装结果为 `BodeResult` dataclass
4. 对比模式下，循环调用 `analyze()` 最多 3 次，封装为 `BodeComparisonResult`

---

### 3.7 噪声传递分析 (`src/core/_noise_analysis.py`)

#### 设计目标
支持在环路任意节点注入特定类型噪声，追踪噪声传递至输出的过程。

#### 支持的噪声类型

| 噪声类型 | 说明 | 数学模型 | 单位 |
|----------|------|----------|------|
| `white_noise` | 白噪声 | 恒定功率谱密度 | Hz/√Hz |
| `flicker_noise` | 1/f 闪烁噪声 | `S(f) ∝ 1/f^α`, α≈1 | Hz/√Hz |
| `shot_noise` | 散粒噪声 | 与光功率成正比的白噪声 | Hz/√Hz |
| `thermal_noise` | 热噪声 | 与电阻、温度成正比 | Hz/√Hz |
| `laser_noise` | 激光器频率噪声 | 特定频率依赖的噪声 | Hz/√Hz |

**注**：所有噪声单位统一使用 `Hz/√Hz`（审阅确认）。

#### 类：`NoiseAnalyzer`

```python
@dataclass
class NoiseSource:
    name: str
    noise_type: str                 # "white_noise" | "flicker_noise" | ...
    location: str                  # "laser" | "detector" | "controller" | "output"
    amplitude: float                # 噪声强度 (Hz/√Hz)
    params: dict                    # 类型特定参数，如 alpha for flicker_noise


@dataclass
class NoiseResult:
    """噪声传递分析结果"""
    freq: np.ndarray
    noise_gain: np.ndarray          # 噪声传递增益 (dB)
    total_noise: np.ndarray          # 总等效噪声谱密度 (Hz/√Hz)
    sources: dict[str, np.ndarray]  # 各噪声源的贡献 (Hz/√Hz)


class NoiseAnalyzer:
    def inject_noise(
        self,
        tf_open: control.TransferFunction,
        noise_sources: list[NoiseSource],
        freq_range: tuple[float, float] = (1e0, 5e6),
        num_points: int = 500,
    ) -> NoiseResult:
        """计算各噪声源在环路中的传递"""
        ...

    def plot_noise(self, result: NoiseResult, ax) -> None:
        """绘制噪声传递图（对数-对数坐标）"""
        ...
```

#### 注入噪声的传递计算
对注入到环路某节点的噪声 `N(s)`，其到输出的传递为：
```
N_output(s) = N(s) × (环路从该节点到输出的传递函数)
```
通过 `control.evalfr()` 在频率域求取响应。

---

### 3.8 配置 I/O (`src/core/_config_io.py`)

#### 设计目标
将用户配置的环路参数保存为文件，并支持重新加载。

#### 文件格式
使用 **YAML**（可读性好，便于用户手动编辑），扩展名 `.pdhloop`。

#### 配置结构

```yaml
# default_loop.yaml
version: "1.0"
loop:
  name: "Default PDH Loop"
  laser:
    type: "first_order"
    modv: 1.0         # MHz/V
    bandwidth: 1e6    # Hz
    delay: 0.0        # s
  detector:
    dc_gain: 1.0          # 直流增益（审阅新增）
    cavity_linewidth: 1e5 # F-P腔线宽 (Hz)
    delay: 100e-9         # 等效延迟 (s)，默认 100 ns
  controller:
    type: "pi"
    gain: 1e4
    zero_freq: 1e3    # Hz
analysis:
  freq_range: [1e0, 5e6]   # 审阅确认: 1e0 ~ 5e6 Hz
  num_points: 500
noise_sources: []
```

#### 函数设计

```python
def save_loop_config(config: dict, path: Path) -> None:
    """保存环路配置到YAML文件"""
    with open(path, "w", encoding="utf-8") as f:
        yaml.safe_dump(config, f, sort_keys=False)


def load_loop_config(path: Path) -> dict:
    """从YAML文件加载环路配置"""
    with open(path, "r", encoding="utf-8") as f:
        return yaml.safe_load(f)


def get_default_config() -> dict:
    """返回内置默认配置"""
    ...
```

---

## 4. UI 层设计

### 4.1 主窗口布局 (`src/ui/main_window.py`)

```
┌─────────────────────────────────────────────────────────────┐
│  菜单栏: 文件 | 环路 | 分析 | 帮助                            │
├─────────────────────────────────────────────────────────────┤
│  工具栏: [新建] [打开] [保存] | [计算Bode] [噪声分析]         │
├────────────────────┬────────────────────────────────────────┤
│                    │                                        │
│   环路组件面板      │        右侧面板（Tab切换）               │
│   (左侧导航)        │                                        │
│                    │   Tab 0: Bode图显示                     │
│   ☑ 激光器调制     │        (matplotlib widget)             │
│   ☑ 鉴频模块       │        [☑ 启用对比模式] [最多3个模型]    │
│   ☑ 伺服控制器     │                                        │
│                    │   Tab 1: 噪声分析                       │
│   [加载示例数据]   │        (噪声注入 + 图表)                │
│                    │                                        │
│                    │   Tab 2: 参数详情                       │
│                    │        (表格形式展示当前参数)            │
│                    │                                        │
├────────────────────┴────────────────────────────────────────┤
│  状态栏: 环路状态 | 增益裕量: XX dB | 相位裕量: XX deg       │
└─────────────────────────────────────────────────────────────┘
```

#### 关键设计约束
- 主窗口仅负责布局和路由用户操作，不直接构造传递函数。
- 左侧组件面板每次选择项时，右侧 Tab 内容不变（避免重复计算）。
- "加载示例数据" 按钮将三部分参数填入编辑控件，同时自动切换到 Bode 图 Tab 并触发计算。
- **对比模式**：在 Bode 图 Tab 中提供 "启用对比模式" 复选框，启用后可加载最多 3 个 `.pdhloop` 文件并叠加显示，各曲线以不同颜色区分。

### 4.2 传递函数编辑控件 (`src/ui/_transfer_function_widget.py`)

#### 类：`TransferFunctionEditor(QWidget)`

该控件根据所选组件类型动态构建表单。鉴频模块编辑控件的特殊字段（审阅后更新）：

| 控件元素 | 对应参数 | 控件类型 |
|----------|----------|----------|
| F-P腔线宽 | `cavity_linewidth` | QDoubleSpinBox (sciNotation, Hz) |
| 等效延迟 | `delay` | QDoubleSpinBox (ns单位，默认 100 ns) |
| 类型下拉框 | `*_type` | QComboBox（仅激光器和伺服控制器显示） |

> **注**：鉴频模块的类型下拉框被移除，其传递函数形式固定为一阶低通 + 延迟，不再由用户选择类型。

#### 信号

```python
class TransferFunctionEditor(QWidget):
    params_changed = Signal(dict)  # 参数变更时发出
    calculation_requested = Signal()  # 用户请求重新计算
```

### 4.3 Bode 图显示控件 (`src/ui/_bode_plot_widget.py`)

#### 类：`BodePlotWidget(QWidget)`

使用 matplotlib 的 `FigureCanvasQTAgg` 嵌入 Qt，绘制双图（幅值+相位），上下排列，共享 x 轴（频率）。

#### 对比模式（审阅新增）

当用户启用对比模式时：
1. 界面上出现"添加模型"按钮，最多允许添加 3 个模型文件
2. 每个模型对应一条独立的开环幅值/相位曲线，颜色固定为 `["#1f77b4", "#ff7f0e", "#2ca02c"]`（蓝/橙/绿）
3. 穿越频率标记、增益/相位裕量标注**仅在当前活动模型（高亮选中）上显示**
4. 图例（legend）显示所有模型的名称

#### 图表元素

| 曲线 | 颜色/线型 | 说明 |
|------|-----------|------|
| 开环幅值 | 蓝色实线 | 左轴 dB |
| 开环相位 | 蓝色虚线 | 右轴 deg |
| 闭环幅值 | 红色实线 | 左轴 dB |
| 穿越频率标记 | 垂直青色虚线 | 标注交叉点（仅活动模型） |
| 增益裕量标注 | 文字注释 | 标在幅值图上（仅活动模型） |
| 相位裕量标注 | 文字注释 | 标在相位图上（仅活动模型） |
| 对比曲线 | 橙/绿实线 | 左轴 dB（对比模式启用时） |

### 4.4 噪声分析控件 (`src/ui/_noise_widget.py`)

#### 类：`NoiseAnalysisWidget(QWidget)`

```
┌──────────────────────────────────────────┐
│  噪声源列表 (QListWidget)                │
│  [+ 添加] [- 移除]                        │
│  ☑ 白噪声 @ Laser    幅度: 1e-6         │
│  ☑ 1/f噪声 @ Detector  幅度: 1e-3       │
├──────────────────────────────────────────┤
│  [运行噪声分析]                           │
├──────────────────────────────────────────┤
│  噪声传递图 (matplotlib)                 │
│  对数-对数坐标，各噪声源分颜色绘制         │
└──────────────────────────────────────────┘
```

#### 噪声注入位置选项
- `laser` — 激光器调制输入
- `detector` — 鉴频模块输出
- `controller` — 伺服控制器输出
- `output` — 最终输出

---

## 5. 模型层设计 (`src/model/`)

### 5.1 环路参数模型 (`src/model/_loop_params_model.py`)

#### 类：`LoopParamsModel(QAbstractTableModel)`

管理环路三部分参数的表格模型，用于右侧"参数详情" Tab 的展示和编辑。

#### 列定义

| 列索引 | 列名 | 字段路径 | 编辑器 |
|--------|------|----------|--------|
| 0 | 组件 | - | QComboBox |
| 1 | 参数名 | - | 只读 |
| 2 | 当前值 | - | QDoubleSpinBox / QComboBox |
| 3 | 单位 | - | 只读 |
| 4 | 默认值 | - | 只读 |

#### 数据结构
内部维护一个 `dict`，key 为组件名（`laser` / `detector` / `controller`），value 为参数字典。通过 `QModelIndex` 映射行列进行读写。

> **注**：鉴频模块的参数为 `dc_gain`（直流增益）、`cavity_linewidth`（F-P腔线宽）和 `delay`（等效延迟），不再包含 `slope` / `detector_type` / `bandwidth`。

### 5.2 Bode 结果模型 (`src/model/_bode_result_model.py`)

#### 类：`BodeResultModel(QAbstractTableModel)`

将 `BodeResult` 中的数值数据暴露为表格模型，供"导出数据"功能使用。

| 列 | 内容 |
|----|------|
| 频率 (Hz) | 频率数组 |
| 开环幅值 (dB) | mag_open |
| 开环相位 (deg) | phase_open |
| 闭环幅值 (dB) | mag_closed |
| 闭环相位 (deg) | phase_closed |

---

## 6. 数据流与线程模型

### 6.1 主线程 / 工作线程划分

| 操作 | 线程 | 原因 |
|------|------|------|
| UI 渲染、用户交互 | 主线程 | Qt UI 必须主线程 |
| 传递函数构建 | 主线程 | 计算量小，低频 |
| Bode 图计算 | **工作线程** | 频率扫描计算量大 |
| 多模型 Bode 对比计算 | **工作线程** | 多次扫描，串行计算 |
| 噪声分析计算 | **工作线程** | 同上 |
| 文件 I/O | **工作线程** | 避免 UI 卡顿 |
| 图表绘制 | 主线程（QMetaCallEvent） | matplotlib Qt 集成要求 |

### 6.2 Worker 模式

```python
# src/core/_workers.py
class BodeCalculationWorker(QRunnable):
    class Signals(QObject):
        finished = Signal(BodeResult)
        error = Signal(str)
        progress = Signal(int, int)  # current, total

    def __init__(self, loop_builder: LoopBuilder, freq_range, num_points):
        super().__init__()
        self._builder = loop_builder
        self._freq_range = freq_range
        self._num_points = num_points

    def run(self):
        result = self._builder.analyzer.analyze(...)
        self.signals.finished.emit(result)


class BodeComparisonWorker(QRunnable):
    class Signals(QObject):
        finished = Signal(BodeComparisonResult)
        error = Signal(str)

    def __init__(
        self,
        loop_builder: LoopBuilder,
        params_list: list[tuple[dict, dict, dict]],
        freq_range: tuple[float, float],
        num_points: int,
        names: list[str],
    ):
        ...

    def run(self):
        # 串行计算每个模型的 Bode 数据
        results = []
        for i, (lp, dp, cp) in enumerate(self._params_list):
            tf_open = self._builder.build_open_loop_with_params(lp, dp, cp)
            tf_closed = self._builder.build_closed_loop(tf_open)
            r = self._builder.analyzer.analyze(
                tf_open, tf_closed,
                self._freq_range, self._num_points,
                self._names[i],
            )
            results.append(r)
        self.signals.finished.emit(BodeComparisonResult(results))
```

### 6.3 数据流向图

```
用户操作 (UI)
    │
    ▼
main_window.py ──调用──▶ LoopBuilder.build_open_loop()
    │                        │
    │ (params_changed 信号)  │ 提取参数
    ▼                        ▼
TransferFunctionEditor  ──更新──▶  LoopParamsModel
    │                              │
    │ (calculation_requested)       │ 触发异步计算
    ▼                              ▼
BodeCalculationWorker ──────▶ python-control 计算
    │                              │
    │ (finished 信号)               │ 返回 BodeResult
    ▼                              ▼
BodePlotWidget.update() ◀──────────┘
    │
    │ (通过 QMetaCallEvent 回到主线程)
    ▼
matplotlib 渲染
```

### 6.4 对比模式数据流

```
用户勾选"启用对比模式" → 点击"添加模型" → 选择 .pdhloop 文件
    │
    ▼
加载参数集 (laser_params, detector_params, controller_params)
    │
    ▼
BodeComparisonWorker ──逐个──▶ python-control 计算 (最多3次)
    │
    ▼
BodePlotWidget.plot_comparison() ◀── BodeComparisonResult
    │
    ▼
matplotlib 多曲线叠加渲染
```

---

## 7. 依赖与安装

### 7.1 pyproject.toml 核心依赖

```toml
[tool.poetry.dependencies]
python = "^3.10"
PySide6 = "^6.5"
numpy = "^1.24"
scipy = "^1.11"
matplotlib = "^3.7"
python-control = "^0.9"
pandas = "^2.0"
pyyaml = "^6.0"
python-magic = { version = "^0.4", markers = "sys_platform != 'win32'" }

[tool.poetry.group.dev.dependencies]
pytest = "^7.4"
pytest-qt = "^4.2"
black = "^23.7"
isort = "^5.12"
mypy = "^1.5"
```

---

## 8. 测试策略

### 8.1 单元测试（core 模块）

| 测试模块 | 测试内容 | 覆盖率目标 |
|----------|----------|-----------|
| `_transfer_functions.py` | 工厂方法、各类型构造、序列化 | ≥90% |
| `_loop_builder.py` | 开环/闭环构造、裕量计算、多参数集构建 | ≥85% |
| `_bode_analysis.py` | 结果正确性、与参考值对比、对比模式 | ≥85% |
| `_noise_analysis.py` | 噪声注入位置、增益计算 | ≥80% |
| `_config_io.py` | 保存/加载往返、异常处理 | ≥90% |

### 8.2 UI 冒烟测试

- 主窗口能正常启动，无崩溃
- 传递函数编辑器参数变更能发出正确信号
- Bode 图控件在接收到 `BodeResult` 后能正确渲染
- 对比模式下加载 3 个模型后图表正确显示 3 条曲线
- 保存/加载对话框能正确读写文件

### 8.3 测试数据

使用 `data/default_loop.yaml` 作为标准测试用例，测试完整计算链路。

---

## 9. 特殊设计决策汇总

| 决策 | 选项 | 选择理由 |
|------|------|----------|
| 反馈极性 | 负反馈 `G/(1+G)` | PDH 环路标准约定（审阅确认） |
| 鉴频模块模型 | 一阶低通 + Padé 延迟 + 可调直流增益 | 转折频率由 F-P 腔线宽决定，含可调直流增益（审阅更新） |
| F-P 腔线宽参数 | `cavity_linewidth` (Hz) | 审阅确认的鉴频模块核心参数 |
| 鉴频模块延迟 | `delay` 默认 100 ns | 审阅确认的等效延迟参数 |
| Padé 近似阶数 | [4/4] 固定 | 审阅确认，激光器/鉴频通用 |
| 频率扫描上限 | 5e6 Hz | 审阅确认（1e0 ~ 5e6 Hz） |
| 噪声单位 | Hz/√Hz | 审阅确认，统一使用该单位 |
| 噪声模型 | 频域 PSD 传递 | 与 Bode 图同一频率框架 |
| 配置格式 | YAML | 用户可读、可手动编辑 |
| 图表导出 | PNG + SVG | 论文/报告双需求 |
| 并行计算 | 暂不引入 | 频率扫描已足够快，单线程更稳定 |
| 多模型对比 | 最多 3 个模型 | 审阅确认的 Bode 图对比需求 |

---

## 10. 审阅确认结果

以下为审阅意见及对应设计更新：

| 问题 | 审阅结论 | 设计更新 |
|------|----------|----------|
| Q1: 鉴频模块相位误差参数建模方式 | 传递函数定义为一阶低通（转折频率由 F-P 腔线宽决定）+ Padé 近似延迟（默认 100 ns），保留直流增益参数 `dc_gain` | 新增 `dc_gain`、`cavity_linewidth` 和 `delay` 参数，移除 `slope`/`bandwidth`/`phase_error` |
| Q2: 激光器调制延迟 Padé 阶数 | 阶数固定为 4 | 文档中明确标注 [4/4] |
| Q3: 闭环传递函数符号约定 | 使用负反馈约定 `G/(1+G)` | 无变化 |
| Q4: 噪声 PSD 单位 | 统一使用 `Hz/√Hz` | 无变化 |
| Q5: 默认频率范围 | 1e0 ~ 5e6 Hz | 更新 `freq_range` 默认值 |
| Q6: 扫频分析 vs. 多模型对比 | 不需要扫频分析；需要多模型 Bode 图对比，最多 3 个模型同时比较 | 新增 F9 功能、`BodeComparisonResult`、`BodeComparisonWorker`、对比模式 UI |

---

*文档版本：1.1.0*
*生成日期：2026-05-07*
*基于审阅意见更新：2026-05-07*
