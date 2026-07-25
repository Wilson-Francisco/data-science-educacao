import urllib
from bs4 import BeautifulSoup
from pathlib import Path
import requests
import typing



def download_dados_web(caminho: typing.Union[str, Path], url: str) -> None:
    """
    Realiza o download dos dados de um link na web

    :param caminho: caminho para extracao dos dados
    :param url: endereco do site a ser baixado
    """
    r = requests.get(url, stream=True)
    with open(caminho, "wb") as arq:
        arq.write(r.content)