import os
from dotenv import load_dotenv
from src.utils.config_manager import resource_path

load_dotenv(resource_path('.env'))

BITRIX_URL = "https://xn--j1ab.xn--l1agf.xn--p1ai/"
PB_URL = "https://pb.nalog.ru/"
EGRUL_URL = "https://egrul.nalog.ru/"
RSMP_URL = "https://rmsp.nalog.ru/"

BITRIX_LOGIN = os.getenv("BITRIX_LOGIN")
BITRIX_PASSWORD = os.getenv("BITRIX_PASSWORD")