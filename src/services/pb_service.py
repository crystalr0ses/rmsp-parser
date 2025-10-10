import requests, time
from config import PB_URL

class PBClient:
    def __init__(self):
        self.session = requests.Session()

    def get_company_data(self, inn: str):
        time.sleep(3)

        res = self.session.post('https://pb.nalog.ru/search-proc.json', 
                        data={
                            'mode': 'search-all', 
                            'queryAll': inn
                        })

        id = res.json()['id']

        time.sleep(3)

        res = self.session.post('https://pb.nalog.ru/search-proc.json',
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
        res = self.session.post('https://pb.nalog.ru/company-proc.json', 
                    data={
                        'token': token,
                        'method': 'get-request'
                    })
        id = res.json()['id']
        token = res.json()['token']
        
        time.sleep(3)

        res = self.session.post('https://pb.nalog.ru/company-proc.json', 
                    data={
                        'token': token,
                        'id': id,
                        'method': 'get-response'
                    })
        
        return res.json()['vyp']
