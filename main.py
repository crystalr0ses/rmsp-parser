import requests
from urllib.request import urlopen, install_opener, build_opener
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
import time
from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.common.keys import Keys
from selenium.common.exceptions import NoSuchElementException, TimeoutException
from selenium.webdriver.support.wait import WebDriverWait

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
PATH_TO_CSV = os.path.join(curdir, 'data', 'fond2025.csv')
PATH_TO_CS2024 = os.path.join(curdir, 'data','complex_services_2024.csv')
PATH_TO_CS2025 = os.path.join(curdir, 'data','complex_services_2025.csv')
RSMP_URL = 'https://rmsp.nalog.ru'
EGRUL_URL = 'https://egrul.nalog.ru'
PB_URL = 'https://pb.nalog.ru/'

BITRIX_URL = "https://xn--j1ab.xn--l1agf.xn--p1ai"
LOGIN = "ko.garlyupina@fond174.pro"
PASSWORD = "ulk5aRtytcEC"

chrome_options = webdriver.ChromeOptions()
chrome_options.add_argument("--log-level=3")

class UL:
    def __init__(self, inn:str, name:str, category, regioncode, cs_reciever_y1, cs_reciever_y2, regApart, debt, FZ):
        self.inn = inn
        self.name = name
        self.category = category
        self.regioncode = regioncode
        self.cs_reciever_y1 = cs_reciever_y1
        self.cs_reciever_y2 = cs_reciever_y2
        self.regApart = regApart
        self.debt = debt
        self.FZ = FZ

    def __iter__(self):
        yield self.inn
        yield self.name
        yield self.category
        yield self.regioncode
        yield self.cs_reciever_y1
        yield self.cs_reciever_y2
        yield self.regApart
        yield self.debt
        yield self.FZ

class IP:
    def __init__(self, inn:str, name:str, category, regioncode, cs_reciever_y1, cs_reciever_y2, debt, FZ):
        self.inn = inn
        self.name = name
        self.category = category
        self.regioncode = regioncode
        self.cs_reciever_y1 = cs_reciever_y1
        self.cs_reciever_y2 = cs_reciever_y2
        self.filler = ''
        self.debt = debt
        self.FZ = FZ

    def __iter__(self):
        yield self.inn
        yield self.name
        yield self.category
        yield self.regioncode
        yield self.cs_reciever_y1
        yield self.cs_reciever_y2
        yield self.filler
        yield self.debt
        yield self.FZ

def get_company_urls(inns):
    driver = webdriver.Chrome(options=chrome_options)
    driver.get(BITRIX_URL)  

    time.sleep(1.5)

    login_input = driver.find_element(By.NAME, "USER_LOGIN")
    login_input.clear()
    login_input.send_keys(LOGIN)

    password_input = driver.find_element(By.NAME, "USER_PASSWORD")
    password_input.clear()
    password_input.send_keys(PASSWORD)

    password_input.send_keys(Keys.ENTER)

    time.sleep(5)
    print("Авторизация завершена")

    driver.get("https://xn--j1ab.xn--l1agf.xn--p1ai/crm/company/list/")


    driver.implicitly_wait(10)

    results = {}
    wait = WebDriverWait(driver, timeout=60)

    for inn in inns:
        search_input = driver.find_element(By.CSS_SELECTOR, ".main-ui-filter-search input")
        search_input.clear()
        search_input.send_keys(str(inn))
        search_input.send_keys(Keys.ENTER)
        

        try:
            wait.until(lambda d: d.find_element(By.ID, 'company_list_table').get_attribute('class') != 'main-grid-table main-grid-table-fade')
            rows = len(driver.find_elements(By.XPATH, '/html/body/table/tbody/tr[2]/td/table/tbody/tr[1]/td[2]/table/tbody/tr[2]/td/div/div[2]/div/div[2]/div[3]/div/form/div[2]/div[1]/div[6]/table/tbody/tr[2]'))
            cols = len(driver.find_elements(By.XPATH, '/html/body/table/tbody/tr[2]/td/table/tbody/tr[1]/td[2]/table/tbody/tr[2]/td/div/div[2]/div/div[2]/div[3]/div/form/div[1]/div[1]/div[6]/table/tbody/tr[2]/td')) 

            for i in range(2, rows):
                value = driver.find_element(By.XPATH, f'/html/body/table/tbody/tr[2]/td/table/tbody/tr[1]/td[2]/table/tbody/tr[2]/td/div/div[2]/div/div[2]/div[3]/div/form/div[1]/div[1]/div[6]/table/tbody/tr[{i}]/td[10]/span')
                print(value)
                    

            url = driver.find_element(By.CSS_SELECTOR, '.crm-client-title-wrapper [href]').get_attribute('href')
            if url:
                results[inn] = url.strip('https://xn--j1ab.xn--l1agf.xn--p1ai')
        except (NoSuchElementException, TimeoutException):
            results[inn] = ''
        print('finished ' + str(inn))
    driver.quit()
    return results


def rate_limit(response):
    print(response.status_code, 'waiting 1min')
    time.sleep(60)           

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

def request_to_pb(inn:str):
    time.sleep(3)

    res = s.post('https://pb.nalog.ru/search-proc.json', 
                    data={
                        'mode': 'search-all', 
                        'queryAll': inn
                    })
    while res.status_code == 400:
        rate_limit(res)
        res = s.post('https://pb.nalog.ru/search-proc.json', 
                data={
                    'mode': 'search-all', 
                    'queryAll': inn
                })
    id = res.json()['id']

    time.sleep(3)

    res = s.post('https://pb.nalog.ru/search-proc.json',
                 data={
                    'id': id,
                    'method': 'get-response'
                 })
    while res.status_code == 400:
        rate_limit(res)
        res = s.post('https://pb.nalog.ru/search-proc.json',
                 data={
                    'id': id,
                    'method': 'get-response'
                 })
    if res.json()['ul']['data']:
        token = res.json()['ul']['data'][0]['token']
    elif res.json()['ip']['data']:
        token = res.json()['ip']['data'][0]['token']
    else:
        return 'данные не найдены'
    
    time.sleep(3)
    res = s.post('https://pb.nalog.ru/company-proc.json', 
                data={
                    'token': token,
                    'method': 'get-request'
                })

    while res.status_code == 400:
        rate_limit(res)

        res = s.post('https://pb.nalog.ru/company-proc.json', 
                 data={
                     'token': token,
                     'method': 'get-request'
                 })
    id = res.json()['id']
    token = res.json()['token']
    
    time.sleep(3)

    res = s.post('https://pb.nalog.ru/company-proc.json', 
                 data={
                     'token': token,
                     'id': id,
                     'method': 'get-response'
                 })
    while res.status_code == 400:
        rate_limit(res)
        res = s.post('https://pb.nalog.ru/company-proc.json', 
                 data={
                     'token': token,
                     'id': id,
                     'method': 'get-response'
                 })

    return res.json()

def pdf_address_checker(address:str):
    if any(map(lambda x: address.lower().find(x) != -1, ['кв.', 'жил. пом.', 'квартира'])):
        return True
    return False
        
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
        _tmp = re.findall(r'(?<!\d)(?:\d{2}(?:\.\d{1,2}){1,3})(?=\s|$|[^\d.])', page.extract_text())
        for x in _tmp:
            res.append(x)
    print(res)
    return okved_codes_scan(res)

def req_to_egrul(inn:str):
    time.sleep(1)
    s.get(EGRUL_URL)
    
    time.sleep(1)
    res = s.post(EGRUL_URL, data={'query':inn, 'region': 74}, cookies=s.cookies)
    if res.json()['t']:
        token = res.json()['t']
    
    time.sleep(1)
    res = s.get(EGRUL_URL + '/search-result/' + token, cookies=res.cookies)
    if res.json()['rows']:
        token = res.json()['rows'][0]['t']

    time.sleep(1)
    s.get(EGRUL_URL + '/vyp-request/' + token, cookies=s.cookies)
    return get_pdf(EGRUL_URL + '/vyp-download/', token=token)

def req_to_rmsp(inn:str):
    req = requests.request('POST', 'https://rmsp.nalog.ru/search-proc.json', data={'query': inn})
    if req.json()['data']:
        data = req.json()['data'][0]
        subject_category, regioncode = \
            data['category'], data['regioncode']
        # company_data = Company(inn, company_name, str(subject_category), regioncode)
    else:
        return ''
    return (subject_category, regioncode)

def get_pdf(url:str, **kwargs):
    '''
        получить имя PDF-файла\n
        :params url: ссылка на ресурс
        :params token: токен
        :return: имя PDF-файла
    '''
    token = kwargs.get('token', None)
    if token:
        with urlopen(url + token.strip('token=')) as fsrc, NamedTemporaryFile(delete=False) as fdst:
            copyfileobj(fsrc, fdst)
            return fdst.name
    else:
        raise FileNotFoundError
    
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
        if any(map(lambda x: x.rstrip().find(str(inn)) != -1, csvfile)):
            return {'result': False, 'reason': 'отказ, получатель КУ'}
    return {'result': True}

s = requests.Session()
s.headers.update({'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64; rv:83.0) Gecko/20100101 Firefox/83.0'})

arr = []
setOfInn = {}
start = datetime.datetime.now()
df = pd.read_csv(PATH_TO_CSV, nrows=30).to_dict('records')

for i, person in enumerate(df):
    if not math.isnan(person['ИНН клиента']):
        setOfInn[i] = int(person['ИНН клиента'])

urls = get_company_urls(list(setOfInn.values()))
print(urls)

pass
for inn in setOfInn.values():
    r = request_to_pb(str(inn))
    if r == 'данные не найдены':
        arr.append(UL(inn, 'данные не найдены','', '', '' ,'' ,'' ,'' ,''))
    else:
        data:dict = r['vyp']
        if len(str(inn)) == 10:
            match (data['sulst_ex']):
                case 10:
                    state = 'действующая организация'
                case 20:
                    state = 'стадия ликвидации'
                case 30:
                    state = 'процесс банкротства'
                case 40:
                    state = 'процесс реорганизации'
                case 50:
                    state = 'деятельность прекращена'
                case 60:
                    state = 'процесс исключения'
            company_name = data['НаимЮЛСокр']
            if 'rsmpcategory' in data:
                match (int(data['rsmpcategory'])):
                    case 1:
                        subject_category = 'микропредприятие'
                    case 2:
                        subject_category = 'малое предприятие'
                    case 3:
                        subject_category = 'среднее предприятие'
            else:
                subject_category = 'не субъект МСП'            
            regioncode = data['КодНО'][:2]
            cs_reciever_1y = 'нет' if look_for_complex_services(PATH_TO_CS2024, inn) else 'да'
            cs_reciever_2y = 'нет' if look_for_complex_services(PATH_TO_CS2025, inn) else 'да'
            regApart = 'да' if pdf_address_checker(data['АдресРФ']) else 'нет'
            if 'totalarrearsum' in data and data['totalarrearsum'] > 50000:
                debt = 'да'
            else:
                debt = 'нет'
            FZ = 'нет' if bool(data['invalid']) else 'да'
            arr.append(UL(inn, company_name, str(subject_category), regioncode, cs_reciever_1y, cs_reciever_2y, regApart, debt, FZ))
        else:
            liq = bool(data['pr_liq'])
            company_name = ' '.join(['ИП', data['Фамилия'], data['Имя'], data['Отчество']])
            if 'rsmpcategory' in data:
                match (int(data['rsmpcategory'])):
                    case 1:
                        subject_category = 'микропредприятие'
                    case 2:
                        subject_category = 'малое предприятие'
                    case 3:
                        subject_category = 'среднее предприятие'
            else:
                subject_category = 'не субъект МСП'  
            regioncode = data['КодНО'][:2]
            # subject_category, regioncode = req_to_rmsp(inn)
            cs_reciever_1y = 'нет' if look_for_complex_services(PATH_TO_CS2024, inn) else 'да'
            cs_reciever_2y = 'нет' if look_for_complex_services(PATH_TO_CS2025, inn) else 'да'
            FZ = 'да' if 'invalid' in data else 'нет'
            arr.append(IP(inn, company_name, str(subject_category), regioncode, cs_reciever_1y, cs_reciever_2y, 'нет', FZ))
    print('parsed ' + str(inn))

# print(egrul_pdf_parser(reader_awda))

if not os.path.exists(os.path.join(curdir, 'data', 'result.csv')):
    with open(os.path.join(curdir, 'data', 'result.csv'), 'x', encoding='utf-8') as f:
        f.write("ИНН,название организации,регион,получатель КУ 2024,получатель КУ 2025,\
                имеется подакцизная деятельность,субъект зарегистрирован в квартире,\
                задолженность,органичения по 129-ФЗ\n")
        # f.write("ФИО,получатель КУ 2024/2025,имеется подакцизная деятельность\n")

f = open(os.path.join(curdir, 'data', 'result.csv'), 'a+', encoding='utf-8')

res = pd.read_csv(os.path.join(curdir, 'data', 'result.csv')).to_dict('split')

for company in arr:
    arr = []
    if company.name == 'данные не найдены':
        f.write(','.join([str(company.inn), company.name]) + '\n')
    else:
        for field in company:
            arr.append(str(field))
        f.write(','.join(arr) + '\n')

f.close()
end = datetime.datetime.now()

print(f'время начала: {start} \nвремя окончания: {end}\n время работы: {end-start}')