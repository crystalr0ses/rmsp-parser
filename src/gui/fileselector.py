from PyQt6.QtWidgets import QDialog, QVBoxLayout, QPushButton, QLineEdit, QFileDialog

class FileSelectorDialog(QDialog):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setWindowTitle("Выбор файла")
        self.setFixedSize(400, 100)
        self.path = ""

        layout = QVBoxLayout()

        self.path_edit = QLineEdit()
        self.pick_button = QPushButton("📂 выбрать файл")
        self.pick_button.clicked.connect(self._choose_file)

        self.ok_button = QPushButton("✅ OK")
        self.ok_button.clicked.connect(self._accept)

        layout.addWidget(self.path_edit)
        layout.addWidget(self.pick_button)
        layout.addWidget(self.ok_button)
        self.setLayout(layout)

    def _choose_file(self):
        file_path, _ = QFileDialog.getOpenFileName(
            self,
            "Выберите CSV-файл",
            "",
            "CSV Files (*.csv);;All Files (*)"
        )
        if file_path:
            self.path_edit.setText(file_path)

    def _accept(self):
        self.path = self.path_edit.text().strip()
        self.accept()
