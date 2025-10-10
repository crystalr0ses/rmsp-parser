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

curdir = os.path.dirname(__file__)
PATH_TO_CSV = os.path.join(curdir, 'data', 'data_main.csv')
PATH_TO_CS2024 = os.path.join(curdir, 'data','complex_services_2024.csv')
PATH_TO_CS2025 = os.path.join(curdir, 'data','complex_services_2025.csv')
RSMP_URL = 'https://rmsp.nalog.ru/'
EGRUL_URL = 'https://egrul.nalog.ru/'
PB_URL = 'https://pb.nalog.ru/'

BITRIX_URL = "https://xn--j1ab.xn--l1agf.xn--p1ai/"
LOGIN = "ko.garlyupina@fond174.pro"
PASSWORD = "ulk5aRtytcEC"

ff_options = webdriver.FirefoxOptions()
ff_options.add_argument('-headless')

class UL:
    def __init__(self, inn:str, name:str, category, regioncode, cs_reciever_y1, cs_reciever_y2, regApart, debt, FZ, score, CP):
        self.inn = inn
        self.name = name
        self.category = category
        self.regioncode = regioncode
        self.cs_reciever_y1 = cs_reciever_y1
        self.cs_reciever_y2 = cs_reciever_y2
        self.regApart = regApart
        self.debt = debt
        self.FZ = FZ
        self.score = score
        self.regOnCP = CP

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
        yield self.score
        yield self.regOnCP

class IP:
    def __init__(self, inn:str, name:str, category, regioncode, cs_reciever_y1, cs_reciever_y2, debt, FZ, score, CP):
        self.inn = inn
        self.name = name
        self.category = category
        self.regioncode = regioncode
        self.cs_reciever_y1 = cs_reciever_y1
        self.cs_reciever_y2 = cs_reciever_y2
        self.filler = ''
        self.debt = debt
        self.FZ = FZ
        self.score = score
        self.regOnCP = CP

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
        yield self.score
        yield self.regOnCP

def get_egrul_pdf(inn):
    resp = requests.post(EGRUL_URL, data={
        'query': inn,
        'region': "77,78,01,02,03,04,05,06,07,08,09,10,11,12,13,14,15,16,17,18,19,20,21,22,23,24,25,26,27,28,29,30,31,32,33,34,35,36,37,38,39,40,41,42,43,44,45,46,47,48,49,50,51,52,53,54,55,56,57,58,59,60,61,62,63,64,65,66,67,68,69,70,71,72,73,74,75,76,79,83,86,87,89,90,91,92,93,94,95,99",
    })

    token = resp.json()['t']

    time.sleep(1)

    resp = requests.get(EGRUL_URL + 'search-result/' + token)

    token_for_pdf = resp.json()['rows'][0]['t']
    
    time.sleep(1)
    
    requests.get(EGRUL_URL + 'vyp-request/' + token_for_pdf)
    while requests.get(EGRUL_URL + 'vyp-status/' + token_for_pdf).json()['status'] != 'ready':
        time.sleep(1)
    return EGRUL_URL + 'vyp-download/' + token_for_pdf

def get_scoring(session, **kwargs):
    regex_for_id = r'name="id"[^>]*value="([^"]*)"'
    regex_for_reg = r'(?:<span data-registered="(.)">)'

    companyUrl = kwargs.get('url', '')
    formData = kwargs.get('formData', {})
    canScoring = kwargs.get('scoring', True)
    
    res = session.get(BITRIX_URL + companyUrl)

    entityId = companyUrl.split('/')[-2]

    subjectRegInFlat = ''
    if formData['regApart']:
        if formData['regApart'] == 'да':
            subjectRegInFlat = '5009'
        else:
            subjectRegInFlat = '5010'
    subjectDebts = '5011' if formData['debt'] == 'да' else '5012'
    subjectFakeData = '5019' if formData['FZ'] == 'да' else '5020'
    
    sessid = re.search('\'bitrix_sessid\':\'([^\']+)\'', res.text)
    if sessid:
        sessid = sessid.group(1)
    
    response = session.post('https://xn--j1ab.xn--l1agf.xn--p1ai/score/?IFRAME=Y&IFRAME_TYPE=SIDE_SLIDER', data={
        'arParams[ENTITY_ID]': entityId,
        'arParams[CACHE_TYPE]': 'A',
        'arParams[~ENTITY_ID]': entityId,
        'arParams[~CACHE_TYPE]': 'A',
    })

    id = re.search(regex_for_id, response.text)
    if id:
        id = id.group(1)
    
    registered = re.search(regex_for_reg, res.text)
    if registered:
        if registered.group(1) == 'N':
            registered = 'нет'
        else: 
            registered = 'да'

    if not canScoring:
        return registered

    prescoring_data_ip = {
        'sending_invite': 'N',
        'stage': 'prescoring',
        'sessid': sessid,
        'arParams[ENTITY_ID]': entityId,
        'arParams[CACHE_TYPE]': 'A',
        'arParams[~ENTITY_ID]': entityId,
        'arParams[~CACHE_TYPE]': 'A',
        'id': id,
        'back_url': '',
        'bpriact_SUBJECT_DEBTS': subjectDebts,
        'bpriact_SUBJECT_FAKE_DATA': subjectFakeData,
    }

    prescoring_data_ul = {
        'sending_invite': 'N',
        'stage': 'prescoring',
        'sessid': sessid,
        'arParams[ENTITY_ID]': entityId,
        'arParams[CACHE_TYPE]': 'A',
        'arParams[~ENTITY_ID]': entityId,
        'arParams[~CACHE_TYPE]': 'A',
        'id': id,
        'back_url': '',
        'bpriact_SUBJECT_REG_IN_FLAT': subjectRegInFlat,
        'bpriact_SUBJECT_DEBTS': subjectDebts,
        'bpriact_SUBJECT_FAKE_DATA': subjectFakeData,
    }

    session.post('https://xn--j1ab.xn--l1agf.xn--p1ai/api/scoring/access/unlock/' + entityId, data={'sessid': sessid})
    if formData['regApart']:
        session.post('https://xn--j1ab.xn--l1agf.xn--p1ai/score/?IFRAME=Y&IFRAME_TYPE=SIDE_SLIDER', data=prescoring_data_ul)
    else:
        session.post('https://xn--j1ab.xn--l1agf.xn--p1ai/score/?IFRAME=Y&IFRAME_TYPE=SIDE_SLIDER', data=prescoring_data_ip)

    time.sleep(2)

    regex = '<.*>([0-9]+)'
    res = session.get('https://xn--j1ab.xn--l1agf.xn--p1ai/api/company/details/' + entityId + '/scoreBlock/?sessid=' + sessid)
    score = re.search(regex, res.text)
    if score:
        if res.json()['data']:
            return (score[1], registered)
        else:
            return (0, registered)

def get_company_urls(inns):
    driver = webdriver.Firefox(options=ff_options)
    driver.get(BITRIX_URL)  

    time.sleep(1)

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
    wait = WebDriverWait(driver, timeout=90)

    for inn in map(str, inns):
        search_input = driver.find_element(By.CSS_SELECTOR, ".main-ui-filter-search input")
        search_input.clear()
        search_input.send_keys(str(inn))
        search_input.send_keys(Keys.ENTER)
        
        wait.until(lambda d: d.find_element(By.ID, 'company_list_table').get_attribute('class') != 'main-grid-table main-grid-table-fade')
        rows = driver.find_elements(By.XPATH, '/html/body/table/tbody/tr[2]/td/table/tbody/tr[1]/td[2]/table/tbody/tr[2]/td/div/div[2]/div/div[2]/div[3]/div/form/div[2]/div[1]/div[6]/table/tbody/tr')

        for i in range(1, len(rows)):
            values = rows[i].text.split('\n')
            if len(values) > 1:
                if inn in values[6:9]:
                    results[inn] = 'crm/company/details/' + values[0] + '/'
            else:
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
            return False
    return True

def request_to_pb(session, inn:str):
    time.sleep(3)

    res = session.post('https://pb.nalog.ru/search-proc.json', 
                    data={
                        'mode': 'search-all', 
                        'queryAll': inn
                    })

    id = res.json()['id']

    time.sleep(3)

    res = session.post('https://pb.nalog.ru/search-proc.json',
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
    res = session.post('https://pb.nalog.ru/company-proc.json', 
                data={
                    'token': token,
                    'method': 'get-request'
                })
    id = res.json()['id']
    token = res.json()['token']
    
    time.sleep(3)

    res = session.post('https://pb.nalog.ru/company-proc.json', 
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

def get_pdf_url(session, token):
    request_data = {
        'params': token,
        'method': 'get-request',
    }

    res = session.post('https://pb.nalog.ru/download-proc.json', data=request_data)
    res = res.json()
    return (res['id'], res['token'])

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
    return okved_codes_scan(res)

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

def get_pdf(url:str):
    '''
        получить имя PDF-файла\n
        :params url: ссылка на ресурс
        :return: имя PDF-файла
    '''
    fsrc = urlopen(url)
    try:
        fdst = NamedTemporaryFile(delete=False)
        try:
            copyfileobj(fsrc, fdst)
            fdst.close()
            return fdst.name
        finally:
            if fdst is not None:
                fdst.close()
    finally:
        fsrc.close()
    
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
            return False
    return True

def main():
    bitrixSession = requests.Session()
    bitrixSession.headers.update({'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64; rv:83.0) Gecko/20100101 Firefox/83.0'})
    bitrixSession.get(BITRIX_URL, auth=(LOGIN, PASSWORD))

    pb_nalogSession = requests.Session()

    arr = []
    setOfInn = set()
    start = datetime.datetime.now()
    df = pd.read_csv(PATH_TO_CSV).to_dict('records')

    for person in df:
        if not math.isnan(int(person['ИНН клиента'])):
            setOfInn.add(str(person['ИНН клиента']).split('.')[0])

    urls = get_company_urls(list(setOfInn))

    for inn in setOfInn:
        try:
            r = request_to_pb(pb_nalogSession, inn)
            
            if r == 'данные не найдены':
                arr.append(UL(inn, 'данных на pb.nalog нет','', '', '' ,'' ,'' ,'' ,'', '', ''))
            else:
                data = r['vyp']

                regioncode = data['КодНО'][:2]

                file_path = get_pdf(get_egrul_pdf(inn))
                if file_path != 'файла не существует':
                    okved_check = okved_parser(
                            PdfReader(file_path)
                        )
                    os.remove(file_path)
                else: 
                    raise FileNotFoundError
                
                scoring = {
                        'result': True,
                        'reason': ''
                    }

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
                            case _:
                                subject_category = 'не субъект МСП'
                    else:
                        subject_category = 'не субъект МСП'        


                    cs_reciever_1y = 'нет' if look_for_complex_services(PATH_TO_CS2024, inn) else 'да'

                    cs_reciever_2y = 'нет' if look_for_complex_services(PATH_TO_CS2025, inn) else 'да'

                    regApart = 'да' if pdf_address_checker(data['АдресРФ']) else 'нет'

                    if 'totalarrearsum' in data and data['totalarrearsum'] > 50000:
                        debt = 'да'
                    else:
                        debt = 'нет'

                    FZ = 'нет' if data['invalid'] == 0 else 'да'

                    formData = {
                        'regApart': regApart,
                        'debt': debt,
                        'FZ': FZ,
                    }

                    CP = ''

                    if subject_category == 'не субъект МСП':
                        scoring['result'] = False
                        scoring['reason'] = 'не субъект МСП'
                    elif regioncode != '74':
                        scoring['result'] = False
                        scoring['reason'] = 'не ЧО'
                    elif cs_reciever_1y == 'да' or cs_reciever_2y == 'да':
                        scoring['result'] = False
                        scoring['reason'] = 'получатель КУ прошлых двух лет'
                    elif state != 'действующая организация':
                        scoring['result'] = False
                        scoring['reason'] = 'недействующая организация'
                    elif not okved_check:
                        scoring['result'] = False
                        scoring['reason'] = 'подакциз'
                    elif not urls[inn]:
                        scoring['result'] = False
                        scoring['reason'] = 'нет данных на мсп'
                    calcScoring = get_scoring(bitrixSession, scoring=scoring['result'], url=urls[inn], formData=formData)
                    if calcScoring:    
                        if type(calcScoring) == str:
                            score = scoring['reason']
                            CP = calcScoring
                        else:
                            score = calcScoring[0]
                            CP = calcScoring[1]
                        
                    arr.append(UL(inn, company_name, subject_category, regioncode, cs_reciever_1y, cs_reciever_2y, regApart, debt, FZ, score, CP))
                elif len(str(inn)) == 12:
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
                            case _:
                                subject_category = 'не субъект МСП'
                    else:
                        subject_category = 'не субъект МСП'
                    
                    regioncode = data['КодНО'][:2]
                    
                    cs_reciever_1y = 'нет' if look_for_complex_services(PATH_TO_CS2024, inn) else 'да'
                    
                    cs_reciever_2y = 'нет' if look_for_complex_services(PATH_TO_CS2025, inn) else 'да'

                    debt = 'нет'
                    
                    FZ = 'да' if 'invalid' in data else 'нет'
                    
                    formData = {
                        'regApart': '',
                        'debt': debt,
                        'FZ': FZ,
                    }

                    CP = ''
                    
                    if subject_category == 'не субъект МСП':
                        scoring['result'] = False
                        scoring['reason'] = 'не субъект МСП'
                    elif regioncode != '74':
                        scoring['result'] = False
                        scoring['reason'] = 'не ЧО'
                    elif cs_reciever_1y == 'да' or cs_reciever_2y == 'да':
                        scoring['result'] = False
                        scoring['reason'] = 'получатель КУ прошлых двух лет'
                    elif liq == True:
                        scoring['result'] = False
                        scoring['reason'] = 'недействующая организация'
                    elif not okved_check:
                        scoring['result'] = False
                        scoring['reason'] = 'подакциз'
                    elif not urls[inn]:
                        scoring['result'] = False
                        scoring['reason'] = 'нет данных на мсп'
                    calcScoring = get_scoring(bitrixSession, scoring=scoring['result'], url=urls[inn], formData=formData)
                    if calcScoring:    
                        if type(calcScoring) == str:
                            score = scoring['reason']
                            CP = calcScoring
                        else:
                            score = calcScoring[0]
                            CP = calcScoring[1]
                    
                    arr.append(IP(inn, company_name, subject_category, regioncode, cs_reciever_1y, cs_reciever_2y, debt, FZ, score, CP))
                else:
                    arr.append(UL(inn, 'ошибка инн', '', '', '', '', '', '', '', '', ''))
            print('parsed ' + str(inn))
        except Exception as e:
            print(f'{e} at {inn}')
            continue

    if not os.path.exists(os.path.join(curdir, 'data', 'result.csv')):
        with open(os.path.join(curdir, 'data', 'result.csv'), 'x', encoding='utf-8') as f:
            f.write("ИНН,название организации,тип предприятия,регион,получатель КУ 2024,получатель КУ 2025,субъект зарегистрирован в квартире,задолженность,органичения по 129-ФЗ,скоринг,зарегистрирован на ЦП\n")

    f = open(os.path.join(curdir, 'data', 'result.csv'), 'a+', encoding='utf-8')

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

if __name__ == '__main__':
    main()