from src.utils.config_manager import load_config
from src.utils.check_data import *
import datetime

class IP():
    def __init__(self, data, url):
        cfg = load_config()
        PATH_TO_CS_1Y = cfg.get("path_to_cs_1y", "")
        PATH_TO_CS_2Y = cfg.get("path_to_cs_2y", "")
        self.inn = data.get('ИННФЛ', '')
        self.url = url
        self.ogrn = data.get('ОГРНИП', '')
        self.name = ' '.join(['ИП', data.get('Фамилия', ''), data.get('Имя', ''), data.get('Отчество', '')])
        liq = data.get('pr_liq', '')
        if liq:
            self.state = 'недействующая организация'
        else:
            self.state = 'действующая организация'
        match (int(data.get('rsmpcategory', 0))):
            case 1:
                subject_category = 'микропредприятие'
            case 2:
                subject_category = 'малое предприятие'
            case 3:
                subject_category = 'среднее предприятие'
            case _:
                subject_category = 'не субъект МСП'
        self.category = subject_category
        self.regioncode = data.get('КодНО', '')[:2]
        self.cs2024 = 'да' if had_complex_services(PATH_TO_CS_1Y, self.inn) else 'нет'
        self.cs2025 = 'да' if had_complex_services(PATH_TO_CS_2Y, self.inn) else 'нет'
        self.reg_apart = ''
        self.debt = 'нет'
        self.fz = 'да' if data.get('invalid', 0) else 'нет'
        self.okved = data.get('КодОКВЭД', '')
        self.score = 0
        self.cp = ''
        self.date = ''
    
    def add_score(self, score, cp):
        self.score = score
        self.cp = cp
        self.date = datetime.date.today()

    def as_list(self):
        return [
            self.inn, self.ogrn, self.name, self.regioncode,
            self.category, self.cs2024, self.cs2025, self.reg_apart,
            self.debt, self.fz, self.okved, self.score, self.cp, self.date
        ]