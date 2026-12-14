from src.logic.main_logic import main

class Controller:
    def process(self, mode, value, progress_signal=None, scoring=False):
        if mode == "single":
            return main(False, inn=value, scoring=scoring, progress=progress_signal)
        elif mode == "batch":
            return main(True, path_to_excel=value, scoring=scoring, progress=progress_signal)
        return "Неизвестный режим"
