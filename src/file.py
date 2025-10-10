import math
import pandas as pd
from config import PATH_TO_CSV
from models.ul import UL
from models.ip import IP
from services.bitrix_service import BXClient
from services.pb_service import PBClient
from utils.csv_tools import save_results
from utils.logger import setup_logger
import logging

setup_logger()
pb = PBClient()
bx = BXClient()

results = []
inns = set()

df = pd.read_csv(PATH_TO_CSV, nrows=10).to_dict('records')

for person in df:
        if not math.isnan(int(person['ИНН клиента'])):
            inns.add(str(person['ИНН клиента']).split('.')[0])

urls = bx.get_company_urls(inns)

buffer_size = 10
for i, inn in enumerate(inns, start=1):
    try:
        data = pb.get_company_data(inn)
        if data:
            url = urls.get(inn, '')
            company = UL(data, url) if len(inn) == 10 else IP(data, url)
            score, cp = bx.get_scoring(company)
            company.add_score(score, cp)         
        else:
            company = (inn, 'данные не найдены')
        results.append(company)
        if i % buffer_size == 0:
            save_results(results)
            results.clear()
    except Exception as e:
        logging.exception(f"ошибка при обработке {inn}")
if results:
    save_results(results)


    
