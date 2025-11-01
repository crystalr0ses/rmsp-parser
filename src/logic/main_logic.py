import math
import pandas as pd
from src.models.ul import UL
from src.models.ip import IP
from src.services.bitrix_service import BXClient
from src.services.pb_service import PBClient
from src.utils.csv_tools import save_results
from src.utils.logger import setup_logger
import logging

setup_logger()
pb = PBClient()
bx = BXClient()

def m_inns(path_to_excel):
    return pd.read_excel(path_to_excel)

def s_inn(inn):
    return pd.Series(inn)

def main(file_mode, **kwargs):
    path_to_excel = kwargs.get('path_to_excel', '').strip('"')
    inn = kwargs.get('inn', '').strip()
    progress_signal = kwargs.get('progress', None)

    results = pd.DataFrame(columns=[
        "ИНН","ОГРН/ОГРНИП","название", "регион", "тип предприятия",
        "получатель КУ в этом году","получатель КУ в прошлом году",
        "зарегистрирован в квартире","имеет задолженность больше 50тыс.",
        "имеет ограничения по 129-ФЗ", "основной оквэд" ,"результат скоринга", "зарегистрирован на ЦП", "дата"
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

    urls = bx.get_company_urls(inns)
    total = len(inns)
    buffer_size = 10

    for i, inn in enumerate(inns, start=1):
        try:
            data = pb.get_company_data(inn)
            if data:
                url = urls.get(inn, '')
                company = UL(data, url) if len(inn) == 10 else IP(data, url)
                score, cp = bx.get_scoring(company)
                company.add_score(score, cp)
                row = pd.DataFrame([company.as_list()], columns=results.columns)
            else:
                row = pd.DataFrame([[inn, 'данные не найдены'] + [''] * (len(results.columns) - 2)], columns=results.columns)
            results = pd.concat([results, row], ignore_index=True)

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
