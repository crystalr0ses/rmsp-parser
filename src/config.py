import os
from dotenv import load_dotenv

load_dotenv()

CURDIR = os.path.dirname(__file__)

PATH_TO_CSV = os.path.join(CURDIR, '..', 'data', 'data_main.csv')
PATH_TO_CS2024 = os.path.join(CURDIR, '..', 'data', 'complex_services_2024.csv')
PATH_TO_CS2025 = os.path.join(CURDIR, '..', 'data', 'complex_services_2025.csv')
RESULT_FILE = os.path.join(CURDIR, '..', 'data', 'result.csv')

BITRIX_URL = "https://xn--j1ab.xn--l1agf.xn--p1ai/"
PB_URL = "https://pb.nalog.ru/"
EGRUL_URL = "https://egrul.nalog.ru/"
RSMP_URL = "https://rmsp.nalog.ru/"

BITRIX_LOGIN = os.getenv("BITRIX_LOGIN")
BITRIX_PASSWORD = os.getenv("BITRIX_PASSWORD")