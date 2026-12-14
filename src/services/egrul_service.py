from shutil import copyfileobj
from tempfile import NamedTemporaryFile
import time
from urllib.request import urlopen
import requests
from src.config import EGRUL_URL
import random


user_agents = [
    "Mozilla/5.0 (Windows NT 10.0; Win64; x64; rv:128.0) Gecko/20100101 Firefox/128.0",
    "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/126.0.0.0 Safari/537.36",
    "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/605.1.15 (KHTML, like Gecko) Version/16.5 Safari/605.1.15",
]

def get_egrul_pdf(inn):
    headers = {
            'User-Agent': random.choice(user_agents),
            'Accept': "text/html,application/xhtml+xml,application/xml;q=0.9,*/*;q=0.8",
            'Accept-Language': "ru-RU,ru;q=0.9,en-US;q=0.8,en;q=0.7",
            'Accept-Encoding': "gzip, deflate, br",
            'Connection': "keep-alive",
            'Upgrade-Insecure-Requests': "1",
        }
    session = requests.Session()
    session.headers.update(headers)

    try:
        resp = session.post(EGRUL_URL, data={'query': inn})
        token = resp.json()['t']

        time.sleep(1)
        data = session.get(EGRUL_URL + 'search-result/' + token).json()
        token_pdf = data['rows'][0]['t']

        session.get(EGRUL_URL + 'vyp-request/' + token_pdf)
        while session.get(EGRUL_URL + 'vyp-status/' + token_pdf).json()['status'] != 'ready':
            time.sleep(1)

        url = EGRUL_URL + 'vyp-download/' + token_pdf
        fsrc = urlopen(url)
    except: 
        get_egrul_pdf(inn)
    fdst = NamedTemporaryFile(delete=False)
    copyfileobj(fsrc, fdst)
    fdst.close()
    return fdst.name