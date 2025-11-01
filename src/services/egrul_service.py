from shutil import copyfileobj
from tempfile import NamedTemporaryFile
import time
from urllib.request import urlopen
import requests
from src.config import EGRUL_URL


def get_egrul_pdf(inn):
    resp = requests.post(EGRUL_URL, data={'query': inn})
    token = resp.json()['t']

    time.sleep(1)
    data = requests.get(EGRUL_URL + 'search-result/' + token).json()
    token_pdf = data['rows'][0]['t']

    requests.get(EGRUL_URL + 'vyp-request/' + token_pdf)
    while requests.get(EGRUL_URL + 'vyp-status/' + token_pdf).json()['status'] != 'ready':
        time.sleep(1)

    url = EGRUL_URL + 'vyp-download/' + token_pdf
    fsrc = urlopen(url)
    fdst = NamedTemporaryFile(delete=False)
    copyfileobj(fsrc, fdst)
    fdst.close()
    return fdst.name