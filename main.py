import sys
from PyQt6.QtWidgets import QApplication
from src.gui.main_window import MainWindow
from src.gui.controller import Controller

def main():
    app = QApplication(sys.argv)
    controller = Controller()
    window = MainWindow(controller)
    window.show()
    sys.exit(app.exec())

if __name__ == "__main__":
    main()
