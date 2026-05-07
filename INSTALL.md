# 安装与部署指南

> PDH-sim 安装说明 · 适用于 Windows / macOS / Linux

---

## 环境要求

| 项目 | 最低要求 | 推荐配置 |
|------|----------|----------|
| Python | 3.10 | 3.11 / 3.12 |
| 内存 | 4 GB | 8 GB |
| 磁盘空间 | 200 MB | 500 MB |
| 显示器 | 1280×720 | 1920×1080 |

---

## 前置依赖

### Python

确认已安装 Python 3.10+：

```bash
python --version
# Python 3.10.13 或更高版本
```

如未安装，推荐使用 [Anaconda](https://www.anaconda.com/) 或 [python.org](https://www.python.org/downloads/)。

### pip

确认 pip 可用：

```bash
pip --version
```

---

## 安装方式

### 方式一：PyPI 安装（推荐用户）

```bash
pip install pdh-sim
```

安装完成后，直接运行：

```bash
pdh-sim
# 或
python -m pdh_sim
```

### 方式二：源码安装（开发者）

```bash
# 克隆仓库
git clone https://github.com/<your-username>/PDH-sim.git
cd PDH-sim

# 创建虚拟环境（推荐）
python -m venv .venv
source .venv/bin/activate      # macOS/Linux
# .venv\Scripts\activate     # Windows

# 安装依赖
pip install -e .
```

### 方式三：便携式运行（无需安装）

```bash
# 仅安装运行时依赖
pip install PySide6 numpy scipy matplotlib pandas pyyaml

# 直接运行主程序
python main.py
```

---

## 运行应用

### 标准启动

```bash
python main.py
```

### 使用 PyInstaller 打包为可执行文件

```bash
# 安装 PyInstaller
pip install pyinstaller

# 打包为单文件可执行程序（无控制台窗口）
pyinstaller --onefile --windowed main.py

# 打包为单文件可执行程序（带控制台窗口，调试用）
pyinstaller --onefile main.py
```

打包完成后，可执行文件位于 `dist/` 目录。

### 使用 cx_Freeze 打包

```bash
pip install cx_Freeze

# 创建 setup.py（项目根目录）
cat > setup.py << 'EOF'
from cx_Freeze import setup, Executable

build_options = {
    "packages": ["PySide6", "numpy", "scipy", "matplotlib", "pandas", "pyyaml"],
    "excludes": [],
    "include_files": ["data/default_loop.yaml"],
}

setup(
    name="PDH-sim",
    version="0.1.0",
    description="PDH环路计算及仿真工具",
    options={"build_exe": build_options},
    executables=[Executable("main.py", base="Win32GUI" if sys.platform == "win32" else None)],
)
EOF

# 执行打包
python setup.py build
```

---

## 验证安装

启动应用后，执行以下检查：

1. **窗口显示**：主窗口正常打开，最小尺寸 1200×800
2. **加载示例**：菜单 **环路 → 加载示例数据**，Bode 图 Tab 显示曲线
3. **状态栏**：底部显示 `增益裕量: XX dB | 相位裕量: XX deg`
4. **保存/加载**：**文件 → 保存**，重新打开后参数一致

---

## 依赖详细说明

| 依赖包 | 版本 | 用途 |
|--------|------|------|
| PySide6 | ≥ 6.7 | GUI 框架（Qt for Python） |
| numpy | ≥ 1.26 | 数值数组、复数运算 |
| scipy | ≥ 1.12 | 信号处理、传递函数计算 |
| matplotlib | ≥ 3.8 | Bode 图绑制 |
| pandas | ≥ 2.2 | 参数表格数据管理 |
| pyyaml | ≥ 6.0 | YAML 配置文件读写 |

**开发额外依赖**：

| 依赖包 | 用途 |
|--------|------|
| pytest | 单元测试 |
| pytest-qt | Qt 组件测试 |
| black | 代码格式化 |
| mypy | 静态类型检查 |

---

## 卸载

```bash
pip uninstall pdh-sim
```

---

## Docker 部署（可选）

创建 `Dockerfile`：

```dockerfile
FROM python:3.11-slim

WORKDIR /app

RUN apt-get update && apt-get install -y \
    libgl1-mesa-glx \
    libegl1-mesa \
    libxkbcommon0 \
    libxcb-cursor0 \
    && rm -rf /var/lib/apt/lists/*

COPY . .
RUN pip install --no-cache-dir -e .

ENV DISPLAY=:0

CMD ["python", "main.py"]
```

构建运行：

```bash
docker build -t pdh-sim .
docker run --rm -e DISPLAY=host.docker.internal:0 pdh-sim
```

---

## 常见问题

### 问题：启动时报错 `No module named 'PySide6'`

**解决**：安装 PySide6

```bash
pip install PySide6
```

### 问题：macOS 上应用无法打开（提示"无法打开，因为来自未识别的开发者"）

**解决**：

1. 进入 **系统设置 → 隐私与安全性**
2. 找到 "已阻止使用 PySide6" 的提示
3. 点击 "仍要打开"

或使用命令行：

```bash
xattr -rd com.apple.quarantine /path/to/pdh-sim.app
```

### 问题：Linux 上 Qt 平台插件缺失

**解决**：安装 Qt 平台依赖

```bash
# Ubuntu/Debian
sudo apt-get install libegl1 libgl1 libxkbcommon0 libxcb-cursor0

# Fedora/RHEL
sudo dnf install mesa-libEGL mesa-libGL libxkbcommon libxcb
```

### 问题：打包后运行时字体显示异常

**解决**：在 `main.py` 中指定字体：

```python
from PySide6.QtGui import QFont
QApplication.setFont(QFont("Microsoft YaHei", 10))  # Windows
QApplication.setFont(QFont("PingFang SC", 10))     # macOS
```

---

## 性能优化建议

| 场景 | 建议 |
|------|------|
| 频繁切换参数 | 减少 `num_points`（如从 500 降至 200）|
| 噪声分析慢 | 降低频率分辨率 |
| 多模型对比 | 限制对比数量（≤ 3）|

---

## 持续集成（CI）配置示例

`.github/workflows/test.yml`：

```yaml
name: Test

on: [push, pull_request]

jobs:
  test:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v4
      - uses: actions/setup-python@v5
        with:
          python-version: '3.11'
      - run: pip install -e .[dev]
      - run: pytest
      - run: black --check src/
      - run: mypy src/
```

---

## 历史版本

| 版本 | 日期 | 变更 |
|------|------|------|
| 0.1.0 | 2026-05-07 | 初始版本，支持三大组件建模、Bode 分析、多模型对比 |
