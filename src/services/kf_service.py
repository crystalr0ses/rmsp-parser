import requests, time, random
from src.config import KF_LOGIN, KF_PASSWORD, KF_URL
from src.utils.check_data import okved_codes_scan_list
from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.common.keys import Keys
from selenium.common.exceptions import NoSuchElementException, TimeoutException
from selenium.webdriver.support.wait import WebDriverWait
from bs4 import BeautifulSoup
from bs4 import ResultSet, Tag
import json
import re


ff_options = webdriver.FirefoxOptions()
# ff_options.add_argument('-headless')
ff_options.set_preference("app.update.auto", False)
ff_options.set_preference("app.update.enabled", False)
ff_options.set_preference("extensions.update.autoUpdateDefault", False)
ff_options.set_preference("browser.search.update", False)
ff_options.set_preference("browser.shell.checkDefaultBrowser", False)
ff_options.set_preference("app.update.service.enabled", False)

class KFClient:
    def __init__(self) -> None:
        self.driver = webdriver.Firefox(options=ff_options)
        self.driver.set_page_load_timeout(180)
        self.driver.implicitly_wait(30)
        self.driver.set_script_timeout(60)

    def get_data(self, inns):
        self.driver.get(KF_URL)

        time.sleep(2)

        swap_to_email = self.driver.find_element(By.XPATH, '/html/body/div[3]/div/div/div[1]/div[1]/a[1]/div')
        swap_to_email.click()

        time.sleep(1)

        login_input = self.driver.find_element(By.XPATH, '//*[@id="email"]')
        login_input.clear()
        login_input.send_keys(KF_LOGIN) # type: ignore

        password_input = self.driver.find_element(By.XPATH, '//*[@id="password"]')
        password_input.clear()
        password_input.send_keys(KF_PASSWORD) # type: ignore

        password_input.send_keys(Keys.ENTER)

        time.sleep(5)

        self.driver.get('https://focus.kontur.ru/search')

        allData = {}
        for i, inn in enumerate(inns):
            try:
                search_input = self.driver.find_element(By.XPATH, '/html/body/div[1]/div/div/div/noindex/div/div/div[1]/div[2]/div/div/div[1]/input')
                search_input.clear()
                search_input.send_keys(str(inn))
                search_input.send_keys(Keys.ENTER)

                time.sleep(3)

                if len(inn) == 12:
                    self.driver.get(f'https://focus.kontur.ru/humanentity?query={inn}')

                    time.sleep(3)

                    hrefs = self.driver.find_elements(
                        By.XPATH,
                        f"//div[contains(@class,'ogrn-inn') and contains(., '{inn}')]"
                        f"/ancestor::li[contains(@class,'graph-item')]"
                        f"//a[contains(@href,'/entity?query=')]"
                    )

                    if hrefs: 
                        if len(hrefs) < 1:
                            pass
                        else:
                            self.driver.get(hrefs[0].get_attribute('href'))

                    time.sleep(3)

                soup = BeautifulSoup(self.driver.page_source, 'html.parser')

                companyName = self.driver.title.split(',')[0]

                if soup.select('#orgInfoContentFieldBrief'):
                    data = soup.select('#orgInfoContentFieldBrief')
                elif soup.select('#indInfoContentFieldBrief'): 
                    data = soup.select('#indInfoContentFieldBrief')
                else:
                    data = {'inn': inn, 
                            'filler': 'данные не найдены'}
                    allData[inn] = data
                    continue
                data = data[0].get_text()

                data = self._make_unique(self._get_text(data))

                address = soup.select('span[itemprop="address"]')

                if len(inn) == 10:
                    data.pop(0)

                taxes = soup.select('#taxes')
                taxes_data = self._get_json(taxes)
                taxes_flag = False
                if taxes_data:
                    for year in taxes_data['yearsTaxes']:
                        if year['debtsSum'] != None:
                            if int(year['debtsSum']) > 50000:
                                taxes_flag = True

                finances = soup.select('#financeJson')
                finances_data = self._get_json(finances)

                _129FZ = soup.select('#egrRecords')
                _129FZ_data = self._get_json(_129FZ)
                _129FZ_flag = False
                for record in _129FZ_data['egrRecords']:
                    if record['typeCategory'] == 'Yellow':
                        _129FZ_flag = True
                
                codes = self._get_okved_codes()
                illegal_codes = okved_codes_scan_list(codes)

                ogrn = data[data.index('ОГРН') + 1]

                
                # markers = ['Регистрирующий орган', 'Налоговый орган']
                # address_marker = next((s for s in data if any(marker in s for marker in markers)), None)
                # if address_marker is not None:
                #     idx = data.index(address_marker)
                #     address = data[idx - 1] if idx > 0 else ''
                # else:
                #     address = ''

                companyType = data[data.index('ИНН') - 1]
                companyStatus = data[0].split('(')[0].strip()


                allData[inn] = {
                    'company_name': companyName,
                    "company_type": companyType,
                    "company_status": companyStatus,
                    'inn': inn,
                    'orgn': ogrn,
                    'address': address,
                    'taxes': 'да' if taxes_flag else 'нет',
                    '129FZ': 'да' if _129FZ_flag else 'нет',
                    'codes': ','.join(codes),
                    'illegal_codes': illegal_codes,
                }

                # brief = soup.find('div', class_='reactInjectedBrief')
                # if brief is not None:
                #     fullData = brief.get_text(separator='-.', strip=True).split('-.')
                    
                #     codes = self._get_okved_codes()

                #     allData[inn] = [company_name, *fullData, codes]

                time.sleep(3)

                if i % 10 == 0:
                    with open('result.txt', 'a+', encoding='utf-8') as f:
                        for company in allData:
                            f.write(';'.join(allData[company].values()))
                            f.write('\n')
                    allData = {}
            except:
                with open('result.txt', 'a+', encoding='utf-8') as f:
                    f.write('ошибка на инн ' + inn)
            if len(inns) < 10:
                with open('result.txt', 'a+', encoding='utf-8') as f:
                        for company in allData:
                            f.write(';'.join(allData[company].values()))
                            f.write('\n')
        return allData
    
    def _get_okved_codes(self):
        id = self.driver.current_url.split('=')[-1]
        self.driver.get(f'https://focus.kontur.ru/activities?query={id}')

        time.sleep(1)
        soup = BeautifulSoup(self.driver.page_source, 'html.parser')
        
        data = soup.find('div', class_='_body_2le3n_41')
        codes = []
        if data is not None:
            codes = data.get_text(separator='-.', strip=True).split('-.')[::2]
        return codes
    
    def _make_unique(self, data):
        uniqueData = []
        for x in data:
            if x not in uniqueData:
                uniqueData.append(x)
        return uniqueData
    
    def _get_json(self, data: ResultSet[Tag]) -> dict:
        if data:
            return json.loads(data[0].get_text())
        else:
            return {}
        
    def _get_text(self, data):
        regex = r'"text"\s*:\s*"([^"]*)"'
        return re.findall(regex, data)


        
    # def extract_texts(self, obj):
    #     texts = []
    #     if isinstance(obj, dict):
    #         for key, value in obj.items():
    #             if key == "text":
    #                 texts.append(value)
    #             else:
    #                 texts.extend(self.extract_texts(value))
    #     elif isinstance(obj, list):
    #         for item in obj:
    #             texts.extend(self.extract_texts(item))
    #     return texts
    