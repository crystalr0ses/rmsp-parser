import requests
from urllib.request import urlopen
import io
import os
import csv
import pandas as pd
import math
from shutil import copyfileobj
from tempfile import NamedTemporaryFile
import re
from PyPDF2 import PdfReader
import datetime

'''
1 - микропредприятие
2 - малое предприятие
'''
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

subject_category = ['1', '2']

curdir = os.path.dirname(__file__)
path_to_csv = os.path.join(curdir, 'data', 'fond2025.csv')
path_to_cs2024 = os.path.join(curdir, 'data','complex_services_2024.csv')
path_to_cs2025 = os.path.join(curdir, 'data','complex_services_2025.csv')

class Company:
    def __init__(self, inn:str, company_name:str, subject_category:str, regioncode:str, token:str):
        self.inn = inn
        self.company_name = company_name
        self.subject_category = subject_category
        self.regioncode = regioncode
        self.token = token

def okved_codes_scan(codes:list):
    '''
    проверка на подакцизную деятельность
    args:
        массив кодов ОКВЭД
    return:
        True - проверка пройдена
        False - найдена подакцизная деятельность
    '''
    # print(codes)
    for code in codes:
        if code[:2] == '05' or code[:2] == '06' or code[:2] == '07' or code in okved_codes:
            return {'result': False, 'reason': 'найдена подакцизная деятельность'}
    return {'result': True}

def pdf_parsing(reader):
    '''
        получение из PDF-файла кодов ОКВЭД\n
        args:
            PDF-файл
        return:
            массив кодов ОКВЭД
    '''
    res = []
    for pageNum in range(len(reader.pages)):
        page = reader.pages[pageNum]
        # print(page.extract_text())
        _tmp = re.findall(r'(?<!\d)(?:\d{2}(?:\.\d{1,2}){1,3})(?=\s|$|[^\d.])', page.extract_text())
        for x in _tmp:
            res.append(x)
    return okved_codes_scan(res)

def req_to_rmsp(inn:str):
    company_data = 0
    if data := get_json(inn):
        # print(data)
        token, company_name, subject_category, regioncode = \
            data['token'], data['name_ex'], data['category'], data['regioncode']
        company_data = Company(inn, company_name, str(subject_category), regioncode, token)
    else:
        company_data = inn
    return company_data

def get_pdf(token:str):
    '''
        получить PDF-файл с rmsp.nalog.ru\n
        args:
            токен из JSON-файла
        return:
            PDF-файл
    '''
    if token:
        with urlopen(f'https://rmsp.nalog.ru/excerpt.pdf?token={token}') as fsrc, NamedTemporaryFile(delete=False) as fdst:
            copyfileobj(fsrc, fdst)
            return fdst.name
    return 'результатов поиска нет'

def get_json(inn:str):
    '''
        получить JSON-файл с rmsp.nalog.ru\n
        args:
            ИНН
        return: 
            JSON-файл с данными поиска
    '''
    req = requests.request('POST', 'https://rmsp.nalog.ru/search-proc.json', data={'query': inn})
    if req.json()['data']:
        return req.json()['data'][0]
    return None
    
def look_for_complex_services(path_to_csv:str, inn:str):
    '''
        поиск совпадений по ИНН в csv-файлах\n
        args:
            путь к файлу
            ИНН
        return:
            False - есть совпадение
            True - совпадений нет
    '''
    with open(path_to_csv, 'r', encoding='utf_8_sig') as csvfile:
        if any(map(lambda x: x.rstrip().find(inn) != -1, csvfile)):
            return {'result': False, 'reason': 'отказ, получатель КУ'}
    return {'result': True}

arr = []
setOfInn = {}
start = datetime.datetime.now()
df = pd.read_csv(path_to_csv, nrows=5).to_dict('records')

for i, person in enumerate(df):
    if not math.isnan(person['ИНН клиента']):
        setOfInn[i] = int(person['ИНН клиента'])

for inn in setOfInn.values():
    company_data = req_to_rmsp(str(inn))
    arr.append(company_data)

if not os.path.exists(os.path.join(curdir, 'data', 'result.csv')):
    with open(os.path.join(curdir, 'data', 'result.csv'), 'x', encoding='utf-8') as f:
        f.write("ИНН,получатель КУ 2024/2025,имеется подакцизная деятельность\n")
        # f.write("ФИО,получатель КУ 2024/2025,имеется подакцизная деятельность\n")

f = open(os.path.join(curdir, 'data', 'result.csv'), 'a+', encoding='utf-8')

res = pd.read_csv(os.path.join(curdir, 'data', 'result.csv')).to_dict('split')

for company in arr:
    if type(company) is str:
        f.write(f'{inn},не зарегистрирован на СМСП,,\n')
        continue
    if len(res['index']) > 0:
        if company.inn in str(res['index']):
            continue
    if company.subject_category != '1' and company.subject_category != '2':
        continue 
    if company.regioncode != '74':
        continue
    pdf_data = get_pdf(company.token)
    reader = PdfReader(pdf_data)
    CSresult = look_for_complex_services(path_to_cs2024, company.inn) \
        and look_for_complex_services(path_to_cs2025, company.inn)
    CSresult = 'нет' if CSresult['result'] else CSresult['reason']
    okvedResult = pdf_parsing(reader)
    okvedResult = 'нет' if okvedResult['result'] else okvedResult['reason']
    f.write(f'{company.inn},\"{CSresult}\",{okvedResult},')
    f.write('\n')
          

f.close()
end = datetime.datetime.now()

print(f'время начала: {start} \nвремя окончания: {end}\n время работы: {end-start}')