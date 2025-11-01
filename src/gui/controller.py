from src.logic.main_logic import main

class Controller:
    def process(self, mode, value, progress_signal=None):
        if mode == "single":
            return main(False, inn=value, progress=progress_signal)
        elif mode == "batch":
            return main(True, path_to_excel=value, progress=progress_signal)
        return "Неизвестный режим"
