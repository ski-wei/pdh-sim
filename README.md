# PDH-sim

PDH（Pound-Drever-Hall）环路计算及仿真桌面工具。

![PySide6](https://img.shields.io/badge/PySide6-6.7+-green) ![Python](https://img.shields.io/badge/Python-3.10+-blue) ![License](https://img.shields.io/badge/License-MIT-lightgrey)

---

## 功能特性

- **传递函数建模**：激光器调制 / 鉴频模块 / 伺服控制器三大组件
- **Bode 图分析**：开环 / 闭环增益相位图，增益裕量 / 相位裕量自动计算
- **多模型对比**：最多 3 个模型同时叠加对比
- **噪声传递分析**：5 种本底噪声源，统一单位 Hz/√Hz
- **配置管理**：YAML 文件保存 / 加载，示例配置开箱即用

---

## 系统要求

| 项目 | 要求 |
|------|------|
| Python | ≥ 3.10 |
| 操作系统 | Windows / macOS / Linux |
| 内存 | ≥ 4 GB |
| 显示器 | 1280 × 720 或更高 |

---

## 安装方式

### 方式一：从 PyPI 安装（推荐）

```bash
pip install pdh-sim
```

### 方式二：从源码安装（开发版）

```bash
git clone https://github.com/<your-username>/PDH-sim.git
cd PDH-sim
pip install -e .
```

### 方式三：便携式运行（无需安装）

```bash
pip install -r requirements.txt
python main.py
```

---

## 依赖列表

| 包 | 版本 | 用途 |
|----|------|------|
| PySide6 | ≥ 6.7 | GUI 框架 |
| numpy | ≥ 1.26 | 数值计算 |
| scipy | ≥ 1.12 | 传递函数、Padé 近似 |
| matplotlib | ≥ 3.8 | Bode 图绑制 |
| pandas | ≥ 2.2 | 表格数据 |
| pyyaml | ≥ 6.0 | 配置文件读写 |

完整依赖见 `pyproject.toml`。

---

## 快速开始

### 1. 启动应用

```bash
python main.py
```

### 2. 加载示例

菜单 **环路 → 加载示例数据**，自动填入默认参数并绘制 Bode 图。

### 3. 修改参数

左侧面板选择组件（激光器 / 鉴频 / 伺服），调整表单参数后点击 **计算 Bode 图**。

### 4. 保存配置

菜单 **文件 → 保存**，导出为 `.pdhloop` 文件。

---

## 项目结构

```
PDH-sim/
├── main.py                        # 应用入口
├── pyproject.toml                 # 项目配置
├── src/
│   ├── core/                      # 业务逻辑（无 Qt 依赖）
│   │   ├── _transfer_functions.py # 传递函数抽象基类
│   │   ├── _laser_modulator.py    # 激光器调制
│   │   ├── _frequency_detector.py # 鉴频模块
│   │   ├── _servo_controller.py   # 伺服控制器
│   │   ├── _loop_builder.py       # 环路组装
│   │   ├── _bode_analysis.py      # Bode 分析
│   │   ├── _noise_analysis.py     # 噪声分析
│   │   └── _config_io.py          # YAML 配置 I/O
│   ├── model/                     # Qt 数据模型
│   │   ├── _loop_params_model.py
│   │   └── _bode_result_model.py
│   └── ui/                        # Qt 视图
│       ├── main_window.py
│       ├── _transfer_function_widget.py
│       ├── _bode_plot_widget.py
│       ├── _noise_widget.py
│       └── _dialogs.py
├── data/
│   └── default_loop.yaml          # 默认配置示例
├── assets/icons/                  # 应用图标
├── tests/                         # 单元测试
└── docs/
    ├── DESIGN.md                  # 代码设计文档
    └── USER_GUIDE.md              # 用户指南
```

---

## 命令行工具

```bash
# 运行测试
pytest

# 代码格式化
black .

# 类型检查
mypy src/

# 打包为可执行文件
pip install pyinstaller
pyinstaller --onefile --windowed main.py
```

---

## 贡献代码

1. Fork 本仓库
2. 创建特性分支：`git checkout -b feature/your-feature`
3. 提交更改：`git commit -m 'Add some feature'`
4. 推送到分支：`git push origin feature/your-feature`
5. 提交 Pull Request

---

## 许可证

MIT License

---

## 联系方式

如有问题或建议，请提交 GitHub Issue。
