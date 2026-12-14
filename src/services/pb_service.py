import requests, time, random
from src.config import PB_URL

user_agents = [
    "Mozilla/5.0 (Windows NT 10.0; Win64; x64; rv:128.0) Gecko/20100101 Firefox/128.0",
    "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/126.0.0.0 Safari/537.36",
    "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/605.1.15 (KHTML, like Gecko) Version/16.5 Safari/605.1.15",
]

class PBClient:
    def __init__(self):
        headers = {
            'User-Agent': random.choice(user_agents),
            'Accept': "text/html,application/xhtml+xml,application/xml;q=0.9,*/*;q=0.8",
            'Accept-Language': "ru-RU,ru;q=0.9,en-US;q=0.8,en;q=0.7",
            'Accept-Encoding': "gzip, deflate, br",
            'Connection': "keep-alive",
            'Upgrade-Insecure-Requests': "1",
        }
        self.session = requests.Session()
        self.session.headers.update(headers)
        

    def get_company_data(self, inn: str):
        try:
            time.sleep(3)

            res = self.session.post(PB_URL + 'search-proc.json', 
                            data={
                                'mode': 'search-all', 
                                'queryAll': inn
                            })

            id = res.json()['id']

            time.sleep(3)

            res = self.session.post(PB_URL + 'search-proc.json',
                        data={
                            'id': id,
                            'method': 'get-response'
                        })
            
            if res.json()['ul']['data']:
                token = res.json()['ul']['data'][0]['token']
            elif res.json()['ip']['data']:
                token = res.json()['ip']['data'][0]['token']
            else:
                return None
            
            time.sleep(3)
            res = self.session.post(PB_URL + 'company-proc.json', 
                        data={
                            'token': token,
                            'method': 'get-request'
                        })
            id = res.json()['id']
            token = res.json()['token']
            
            time.sleep(3)

            res = self.session.post(PB_URL + 'company-proc.json', 
                        data={
                            'token': token,
                            'id': id,
                            'method': 'get-response'
                        })
            
            return res.json()['vyp']
        except (KeyError):
            self.get_company_data(inn)
