from PyQt6.QtCore import QObject, pyqtSignal

class Worker(QObject):
    finished = pyqtSignal()
    message = pyqtSignal(str)
    progress = pyqtSignal(int)

    def __init__(self, controller, mode, value, scoring):
        super().__init__()
        self.controller = controller
        self.mode = mode
        self.value = value
        self.scoring = scoring

    def run(self):
        try:
            result = self.controller.process(self.mode, self.value, self.progress, self.scoring)
            self.message.emit(result)
        except Exception as e:
            self.message.emit(f"Ошибка: {e}")
        finally:
            self.finished.emit()
