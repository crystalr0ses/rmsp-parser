import re
import time
from PyPDF2 import PdfReader
import requests
from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.common.keys import Keys
from selenium.common.exceptions import NoSuchElementException, TimeoutException
from selenium.webdriver.support.wait import WebDriverWait

from src.config import BITRIX_LOGIN, BITRIX_PASSWORD, BITRIX_URL
from src.utils.check_data import eligibilityCheck
from src.services.egrul_service import get_egrul_pdf

ff_options = webdriver.FirefoxOptions()
ff_options.add_argument('-headless')
ff_options.set_preference("app.update.auto", False)
ff_options.set_preference("app.update.enabled", False)
ff_options.set_preference("extensions.update.autoUpdateDefault", False)
ff_options.set_preference("browser.search.update", False)
ff_options.set_preference("browser.shell.checkDefaultBrowser", False)
ff_options.set_preference("app.update.service.enabled", False)

class BXClient:
    def __init__(self):
        self.session = requests.Session()
        self.session.headers.update({'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64; rv:83.0) Gecko/20100101 Firefox/83.0'})
        self.session.get(BITRIX_URL, auth=(BITRIX_LOGIN, BITRIX_PASSWORD)) # type: ignore

    def get_company_urls(self, inns):
        driver = webdriver.Firefox(options=ff_options)
        driver.get(BITRIX_URL)

        time.sleep(1)

        login_input = driver.find_element(By.NAME, "USER_LOGIN")
        login_input.clear()
        login_input.send_keys(BITRIX_LOGIN) # type: ignore

        password_input = driver.find_element(By.NAME, "USER_PASSWORD")
        password_input.clear()
        password_input.send_keys(BITRIX_PASSWORD) # type: ignore

        password_input.send_keys(Keys.ENTER)

        time.sleep(5)

        driver.set_page_load_timeout(180)
        driver.implicitly_wait(30)
        driver.set_script_timeout(60)

        driver.get("https://xn--j1ab.xn--l1agf.xn--p1ai/crm/company/list/")

        driver.implicitly_wait(10)

        results = {}
        wait = WebDriverWait(driver, timeout=90)

        for inn in inns:
            search_input = driver.find_element(By.CSS_SELECTOR, ".main-ui-filter-search input")
            search_input.clear()
            search_input.send_keys(str(inn))
            search_input.send_keys(Keys.ENTER)
            
            wait.until(lambda d: d.find_element(By.ID, 'company_list_table').get_attribute('class') != 'main-grid-table main-grid-table-fade')
            rows = driver.find_elements(By.XPATH, '/html/body/table/tbody/tr[2]/td/table/tbody/tr[1]/td[2]/table/tbody/tr[2]/td/div/div[2]/div/div[2]/div[4]/div/form/div[2]/div[1]/div[6]/table/tbody/tr')

            for i in range(1, len(rows)):
                values = rows[i].text.split('\n')
                if len(values) > 1:
                    if inn in values:
                        results[inn] = 'crm/company/details/{}/'.format(values[0])
                else:
                    results[inn] = ''
        driver.quit()
        return results

    def get_scoring(self, company):  
        regex_for_id = r'name="id"[^>]*value="([^"]*)"'
        regex_for_reg = r'(?:<span data-registered="(.)">)'

        res = self.session.get(BITRIX_URL + company.url, timeout=(30,180))

        if company.url:
            entityId = company.url.split('/')[-2]
        else:
            return ('нет на мсп', '')
        
        sessid = re.search('\'bitrix_sessid\':\'([^\']+)\'', res.text)
        if sessid:
            sessid = sessid.group(1)

        self.session.get('https://xn--j1ab.xn--l1agf.xn--p1ai/api/company/details/{}/scoreBlock/?sessid={}'.format(entityId, sessid), timeout=(30,180))
        self.session.get('https://xn--j1ab.xn--l1agf.xn--p1ai/api/company/details/{}/score/?sessid={}'.format(entityId, sessid), timeout=(30,180))

        
        response = self.session.post('https://xn--j1ab.xn--l1agf.xn--p1ai/score/', data={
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

        result, reason = eligibilityCheck(company, PdfReader(get_egrul_pdf(company.inn)))

        if not result:
            return (reason, registered)
        
        if company.reg_apart:
            if company.reg_apart == 'да':
                subjectRegInFlat = '5009'
            else:
                subjectRegInFlat = '5010'
        subjectDebts = '5011' if company.debt == 'да' else '5012'
        subjectFakeData = '5019' if company.fz == 'да' else '5020'

        approving = {
                'sending_invite': 'N',
                'approve': 'Y',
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

        prescoring = {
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

        if len(company.inn) == 10:
            approving['bpriact_SUBJECT_REG_IN_FLAT'] = subjectRegInFlat
        
        self.session.post('https://xn--j1ab.xn--l1agf.xn--p1ai/api/scoring/access/unlock/{}/'.format(entityId), data={'sessid': sessid}, timeout=(30,180))
        self.session.post('https://xn--j1ab.xn--l1agf.xn--p1ai/score/', data=approving, timeout=(30,180))
        self.session.post('https://xn--j1ab.xn--l1agf.xn--p1ai/score/', data=prescoring, timeout=(30,180))
        
        time.sleep(2)
        
        regex = '<.*>([0-9]+)'
        res = self.session.get('https://xn--j1ab.xn--l1agf.xn--p1ai/api/company/details/{}/scoreBlock/?sessid={}'.format(entityId, sessid))

        resp = self.session.get('https://xn--j1ab.xn--l1agf.xn--p1ai/api/company/details/{}/score/?sessid={}'.format(entityId, sessid))
        score = re.search(regex, res.text)
        if resp.json()['data']:
            if score:
                return (score[1], registered)
            else:
                return (0, registered)
        else:
            return (1, 2)