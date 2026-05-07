"""PDH-sim: PDH环路计算及仿真工具

应用入口，仅负责初始化 QApplication 并启动主窗口。
业务逻辑必须位于 src/ 内。
"""

import sys
from PySide6.QtWidgets import QApplication

from src.ui.main_window import MainWindow


def main() -> int:
    """应用入口函数。"""
    app = QApplication(sys.argv)
    app.setApplicationName("PDH-sim")
    app.setOrganizationName("PDH-sim")

    window = MainWindow()
    window.show()

    return app.exec()


if __name__ == "__main__":
    sys.exit(main())
