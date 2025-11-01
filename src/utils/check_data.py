import re
import pandas as pd

okved_codes = [
    "08.11.1", "08.91", "08.93", "08.99.2", "08.99.21", 
    "08.99.22", "08.99.23", "08.99.3", "08.99.31", "08.99.32", "08.99.33", 
    "08.99.34", "08.99.35", "08.99.36", "11.01", "11.01.1", "11.01.2", 
    "11.01.3", "11.01.4", "11.02", "11.03", "11.04", "11.05", "12.0", 
    "12.00.1", "12.00.2", "12.00.3", "19.2", "19.20", "19.20.1", "19.20.2", 
    "19.20.9", "29.10.2", "45.11.1", "45.11.2", "45.11.3", "45.11.31", 
    "45.11.39", "45.11.4", "45.11.41", "45.11.49", "46.34.2", "46.34.21", 
    "46.34.22", "46.34.23", "46.34.3", "46.35", "46.71", "46.71.1", 
    "46.71.2", "46.71.3", "46.71.4", "46.71.5", "46.71.51", "46.71.52", 
    "47.25.1", "47.25.11", "47.25.12", "47.26", "47.3", "47.30", "47.30.1", 
    "47.30.11", "47.99.3", "01.15", "01.21", "29.1", "29.10", "30.91", 
    "45.1", "45.11", "45.4", "45.40", "45.40.1", "45.40.2", "45.40.3", 
    "45.40.4", "46.12", "46.12.1", "46.17", "46.17.22", "46.17.23", 
    "46.17.3", "46.21", "46.21.2", "46.3", "47.11", "47.2", "47.25", 
    "47.81", "47.81.1", "47.81.2"
]

def okved_parser(reader):
    '''
        получение кодов ОКВЭД из PDF-файла

        :param reader: PDF-файл
        :type reader: PdfReader
        :return: массив кодов ОКВЭД
    '''
    res = []
    for pageNum in range(len(reader.pages)):
        page = reader.pages[pageNum]
        # print(page.extract_text())
        _tmp = re.findall(r'(?<!\d)(?:\d{2}(?:\.\d{1,2}){1,3})(?=\session|$|[^\d.])', page.extract_text())
        for x in _tmp:
            res.append(x)
    return res

def okved_codes_scan(reader):
    '''
    проверка на подакцизную деятельность
    args:
        массив кодов ОКВЭД
    return:
        True - проверка пройдена
        False - найдена подакцизная деятельность
    '''
    codes = okved_parser(reader)
    for code in codes:
        if code[:2] == '05' or code[:2] == '06' or code[:2] == '07' or code in okved_codes:
            return code
    return True

def pdf_address_checker(address:str):
    if any(map(lambda x: address.lower().find(x) != -1, ['кв.', 'жил. пом.', 'квартира'])):
        return True
    return False

def had_complex_services(path_to_xlsx:str, inn:str):
    '''
        поиск совпадений по ИНН в csv-файлах\n
        args:
            путь к файлу
            ИНН
        return:
            True - есть совпадение
            False - совпадений нет
    '''
    xlsx = pd.read_excel(path_to_xlsx)
    for row in xlsx.values:
        if inn in map(str, row):
            return True
    return False
    # with open(path_to_xlsx, 'r', encoding='utf_8_sig') as xlsxfile:
    #     if any(map(lambda x: x.rstrip().find(str(inn)) != -1, xlsxfile)):
    #         return False
    # return True

def eligibilityCheck(c, pdf):
    result = False
    reason = ''
    okved_code = okved_codes_scan(pdf)
    if c.category == 'не субъект МСП':
        reason = 'не субъект МСП'        
    elif c.regioncode != '74':
        reason = 'не ЧО'
    elif c.cs2024 == 'да' or c.cs2025 == 'да':
        reason = 'получатель КУ прошлых двух лет'
    elif c.state != 'действующая организация':
        reason = 'недействующая организация'
    elif c.url == '':
        reason = 'нет на мсп'
    else:
        result = True
    return (result, reason)
