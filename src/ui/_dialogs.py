"""对话框模块。"""

from PySide6.QtWidgets import QDialog, QFileDialog, QMessageBox


class SaveLoadDialog(QFileDialog):
    """保存/加载对话框基类。"""

    pass


class AboutDialog(QMessageBox):
    """关于对话框。"""

    @staticmethod
    def show(parent, app_name: str, version: str, description: str) -> None:
        """显示关于对话框。

        Args:
            parent: 父窗口。
            app_name: 应用名称。
            version: 版本号。
            description: 描述文本。
        """
        QMessageBox.about(
            parent,
            f"关于 {app_name}",
            f"{app_name}\n\n版本: {version}\n\n{description}"
        )
