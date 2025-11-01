from PyQt6.QtWidgets import (
    QDialog, QVBoxLayout, QLabel, QLineEdit,
    QSpinBox, QPushButton, QMessageBox, QFileDialog
)
from src.utils.config_manager import load_config, save_config
from src.gui.fileselector import FileSelectorDialog


class SettingsDialog(QDialog):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setWindowTitle("Настройки")
        self.config = load_config()
        self._setup_ui()

    def _setup_ui(self):
        layout = QVBoxLayout()

        self.path_to_cs_1y = QLineEdit(self.config.get("path_to_cs_1y", ""))
        btn_select_2024 = QPushButton("📂 выбрать")
        btn_select_2024.clicked.connect(lambda: self._select_file(self.path_to_cs_1y))
        self.path_to_cs_2y = QLineEdit(self.config.get("path_to_cs_2y", ""))
        btn_select_2025 = QPushButton("📂 выбрать")
        btn_select_2025.clicked.connect(lambda: self._select_file(self.path_to_cs_2y))
        self.path_to_save_location = QLineEdit(self.config.get("path_to_save_loc", ""))
        btn_select_save_loc = QPushButton("📂 выбрать")
        btn_select_save_loc.clicked.connect(lambda: self._select_folder(self.path_to_save_location))
        self.last_mode = QLineEdit(self.config.get("last_mode", ""))

        save_button = QPushButton("Сохранить")
        save_button.clicked.connect(self._save)

        layout.addWidget(QLabel("путь к файлу КУ прошлого года:"))
        layout.addWidget(self.path_to_cs_1y)
        layout.addWidget(btn_select_2024)
        layout.addWidget(QLabel("путь к файлу КУ позапрошлого года:"))
        layout.addWidget(self.path_to_cs_2y)
        layout.addWidget(btn_select_2025)
        layout.addWidget(QLabel("путь к сохранению результатов:"))
        layout.addWidget(self.path_to_save_location)
        layout.addWidget(btn_select_save_loc)
        layout.addWidget(save_button)

        self.setLayout(layout)

    def _save(self):
        self.config["path_to_cs_1y"] = self.path_to_cs_1y.text()
        self.config["path_to_cs_2y"] = self.path_to_cs_2y.text().strip('"')
        self.config["path_to_save_loc"] = self.path_to_save_location.text().strip('"')
        self.config["last_mode"] = self.last_mode.text().strip()

        save_config(self.config)
        QMessageBox.information(self, "Настройки", "Изменения сохранены.")
        self.accept()

    def _select_file(self, line_edit):
        file_path, _ = QFileDialog.getOpenFileName(self, "выберите файл", filter='*.xls *.xlsx')
        if file_path:
            line_edit.setText(file_path)

    def _select_folder(self, line_edit):
        file_path = QFileDialog.getExistingDirectory(self, 'выберите папку')
        if file_path:
            line_edit.setText(file_path)
