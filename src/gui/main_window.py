from PyQt6.QtWidgets import (
    QMainWindow, QWidget, QVBoxLayout, QRadioButton,
    QLineEdit, QPushButton, QMessageBox, QProgressBar, QFileDialog,
    QCheckBox
)
from PyQt6.QtCore import QThread
from src.gui.worker import Worker
from src.utils.config_manager import load_config
from src.gui.settings import SettingsDialog

class MainWindow(QMainWindow):
    def __init__(self, controller):
        super().__init__()
        self.config = load_config()

        self.controller = controller
        self.setWindowTitle("иннщик")

        self._setup_menu()
        self._setup_ui()

    def _setup_menu(self):
        menubar = self.menuBar()
        settings_menu = menubar.addMenu("Меню")
        settings_action = settings_menu.addAction("Настройки")
        settings_action.triggered.connect(self._open_settings)

    def _setup_ui(self):
        self.radio_one = QRadioButton("один ИНН")
        self.radio_many = QRadioButton("несколько ИНН")
        self.radio_one.setChecked(self.config.get("last_mode") == "single")

        self.input_one = QLineEdit()
        self.input_one.setPlaceholderText("введите ИНН")
        self.input_many = QLineEdit()
        self.input_many.setPlaceholderText("путь к файлу")
        self.btn_file_select = QPushButton("📂 выбрать")
        self.btn_file_select.clicked.connect(lambda: self._select_file(self.input_many))
        self.input_many.setEnabled(self.config.get("last_mode") == "batch")
        self.btn_file_select.setEnabled(self.config.get("last_mode") == "batch")

        self.checkbox = QCheckBox('считать скоринг')

        self.button = QPushButton("получить данные")
        self.progress = QProgressBar()
        self.progress.setVisible(False)

        layout = QVBoxLayout()
        for w in [self.radio_one, self.input_one, self.radio_many, self.input_many, self.btn_file_select, self.checkbox, self.button, self.progress]:
            layout.addWidget(w)

        container = QWidget()
        container.setLayout(layout)
        self.setCentralWidget(container)

        self.radio_one.clicked.connect(self._mode_one)
        self.radio_many.clicked.connect(self._mode_many)
        self.button.clicked.connect(self._run_main)

    def _open_settings(self):
        dlg = SettingsDialog(self)
        dlg.exec()
        self.config = load_config()

    def _mode_one(self):
        self.input_one.setEnabled(True)
        self.input_many.setEnabled(False)
        self.btn_file_select.setEnabled(False)
        self.input_many.clear()

    def _mode_many(self):
        self.input_one.setEnabled(False)
        self.input_many.setEnabled(True)
        self.btn_file_select.setEnabled(True)
        self.input_one.clear()

    def _run_main(self):
        if self.radio_one.isChecked():
            value = self.input_one.text().strip()
            mode = "single"
        else:
            value = self.input_many.text().strip()
            mode = "batch"

        if not value:
            QMessageBox.warning(self, "Ошибка", "Введите данные")
            return

        scoring = self.checkbox.isChecked()

        self.progress.setValue(0)
        self.progress.setVisible(True)
        self.button.setEnabled(False)

        self.thread = QThread()
        self.worker = Worker(self.controller, mode, value, scoring)
        self.worker.moveToThread(self.thread)

        self.thread.started.connect(self.worker.run)
        self.worker.progress.connect(self._update_progress)
        self.worker.message.connect(self._show_message)
        self.worker.finished.connect(self._task_done)
        self.worker.finished.connect(self.thread.quit)
        self.worker.finished.connect(self.worker.deleteLater)
        self.thread.finished.connect(self.thread.deleteLater)

        self.thread.start()

    def _select_file(self, line_edit):
        file_path, _ = QFileDialog.getOpenFileName(self, "выберите файл", filter='*.xls *.xlsx')
        if file_path:
            line_edit.setText(file_path)

    def _update_progress(self, value):
        self.progress.setValue(value)

    def _show_message(self, text):
        QMessageBox.information(self, "Результат", text)

    def _task_done(self):
        self.progress.setVisible(False)
        self.button.setEnabled(True)
