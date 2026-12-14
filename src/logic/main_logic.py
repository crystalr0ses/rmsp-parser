import math
import pandas as pd
from src.models.ul import UL
from src.models.ip import IP
from src.services.bitrix_service import BXClient
from src.services.pb_service import PBClient
from src.services.kf_service import KFClient
from src.utils.csv_tools import save_results
from src.utils.logger import setup_logger
from src.services.egrul_service import get_egrul_pdf
import logging
import time

setup_logger()
pb = PBClient()
bx = BXClient()
kf = KFClient()

def m_inns(path_to_excel):
    return pd.read_excel(path_to_excel)

def s_inn(inn):
    return pd.Series(inn)

def main(file_mode, **kwargs):
    path_to_excel = kwargs.get('path_to_excel', '').strip('"')
    inn = kwargs.get('inn', '').strip()
    getScoring = kwargs.get('scoring',None)
    progress_signal = kwargs.get('progress', None)

    results = pd.DataFrame(columns=[
        "ИНН","ОГРН/ОГРНИП","название", "регион", "тип предприятия",
        "зарегистрирован в квартире","имеет задолженность больше 50тыс.",
        "имеет ограничения по 129-ФЗ", "основной оквэд", "подакциз", "результат скоринга", "зарегистрирован на ЦП", "дата"
    ])
    inns = set()

    if file_mode:
        df = m_inns(path_to_excel)
        for person in df.values:
            try:
                if not math.isnan(int(person[0])):
                    inns.add(str(person[0]).split('.')[0])
            except:
                continue
    else:
        inns = s_inn(inn)

    if getScoring:
        urls = bx.get_company_urls(inns)
    else:
        urls = {}
    total = len(inns)
    buffer_size = 10

    data = kf.get_data(inns)

    for i, inn in enumerate(data, start=1),:
        try:
            if data:
                url = urls.get(inn, '')
                company = UL(data[inn], url) if len(inn) == 10 else IP(data[inn], url)
                if getScoring:
                    score, cp = bx.get_scoring(company)
                    company.add_score(score, cp)
                row = pd.DataFrame([company.as_list()], columns=results.columns)
            else:
                row = pd.DataFrame([[inn, 'данные не найдены'] + [''] * (len(results.columns) - 2)], columns=results.columns)
            results = pd.concat([results, row], ignore_index=True)
            time.sleep(2)

            if i % buffer_size == 0:
                save_results(results)
                results = results[:0]

            if progress_signal:
                progress_signal.emit(int((i / total) * 100))

        except Exception as e:
            logging.exception(f"ошибка при обработке {inn}")

    if results.size:
        save_results(results)

    if progress_signal:
        progress_signal.emit(100)


    return f"Обработка завершена. Всего обработано: {total} ИНН."
