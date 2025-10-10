import csv, os
from config import RESULT_FILE

def save_results(entities):
    header = [
        "ИНН","ОГРН","название", "регион", "тип предприятия",
        "получатель КУ 2024","получатель КУ 2025",
        "зарегистрирован в квартире","задолженность",
        "органичения по 129-ФЗ","скоринг","зарегистрирован на ЦП"
    ]

    file_exists = os.path.exists(RESULT_FILE)
    if not file_exists:
        f = open(RESULT_FILE, "x", encoding='utf-8', newline='')
        writer = csv.writer(f)
        writer.writerow(header)
        f.close()
    with open(RESULT_FILE, 'a', encoding='utf-8', newline='') as f:
        writer = csv.writer(f)
        for e in entities:
            if type(e) == tuple:
                writer.writerow(e)
            else:
                writer.writerow(e.as_list())
            