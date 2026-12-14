from src.utils.config_manager import load_config
from src.utils.check_data import *
from PyPDF2 import PdfReader
from src.services.egrul_service import get_egrul_pdf
import datetime

class UL():
    def __init__(self, data, url):
        self.inn = data.get('ИНН', '')
        self.url = url
        self.ogrn = data.get('ОГРН', '')
        self.name = data.get('Наименование', '')
        self.state = data.get('Статус', '')
        self.category = data.get('Тип', '')
        self.address = data.get('Адрес', '')
        self.reg_apart = 'да' if pdf_address_checker(data.get('АдресРФ', '')) else 'нет'
        self.debt = 'да' if data.get('totalarrearsum', 0) > 50000 else 'нет'
        self.fz = 'да' if data.get('invalid', 0) else 'нет'
        self.okved = data.get('ОКВЭД', '')
        self.podak = okved_codes_scan(PdfReader(get_egrul_pdf(self.inn)))
        self.score = 0
        self.cp = ''
        self.date = ''

    def add_score(self, score, cp):
        self.score = score
        self.cp = cp
        self.date = datetime.date.today()

    def as_list(self):
        return [
            self.inn, self.ogrn, self.name, self.address,
            self.category, self.reg_apart, 
            self.debt, self.fz, self.okved, self.podak, self.score, self.cp, self.date
        ]
    