import abc
import typing
import pandas as pd
from pathlib import Path
from src.aquisicao.base_etl import BaseETL
import urllib
from bs4 import BeautifulSoup
from pathlib import Path
import requests
import os



class BaseINEPETL(BaseETL, abc.ABC):
    """
    Classe que estrutura como qualquer objeto de ETL deve funcionar
    para baixar os dados do INEP
    """
    caminho_entrada: Path
    caminho_saida: Path
    _dados_entrada: typing.Dict[str, pd.DataFrame]
    _dados_saida: typing.Dict[str, pd.DataFrame]


    URL: str = "https://www.gov.br/inep/pt-br/acesso-a-informacao/dados-abertos/microdados/"


    def __init__(self, entrada: str, saida: str, base: str, criar_caminho: bool = True) -> None:
        """
        Instancia o objeto de ETL INEP

        :param entrada: String com caminho para pasta de entrada
        :param saida: String com caminho para pasta de saida
        :param base: Nome da base que vai na URL do INEP
        :param criar_caminho: flag indicando se devemos criar os caminhos
        """

        super().__init__(entrada, saida, criar_caminho)

        self._url = f"{self.URL} / {base}"


    def ler_pagina_inep(self) -> typing.Dict[str, str]:
        """
        Realiza o web-scraping da pagina de dados do INEP
        :return: Dicionario com nome do arquivo e link para a pagina
        """
        html = urllib.request.urlopen(self._url).read()
        soup = BeautifulSoup(html, features="html.parser")
        return {tag["href"].split("escolar_")[-1]: tag["href"] for tag in soup.find_all("a", {"class": "external-link"})}



    def dicionario_para_baixar(self) -> typing.Dict[str, str]:
        """
        Le os conteudos da pasta de dados e seleciona apenas os arquivos
        a serem baixados como complementares

        :return: Dicionario com nome do arquivo e link para a pagina
        """
        para_baixar = self.ler_pagina_inep() 
        baixados = os.listdir(str(self.caminho_entrada))

        return {arq: link for arq, link in para_baixar.items() if arq not in baixados}






    @abc.abstractmethod
    def extract(self) -> None:
        """
        Extrai os dados do objeto
        """


    @abc.abstractmethod
    def transform(self) -> None:
        """
        Transforma os dados e os adequa para os formatos de saida de interesse
        """

  
    def load(self) -> None:
        """
        Exporta os dados transformados
        """
        for arq, df in self.dados_saida.items():
            df.to_parquet(self.caminho_saida / arq, index=False)



    def pipeline(self) -> None:
        """
        Executa o pipeline completo de tratamento de dados
        """
        self.extract()
        self.transform()
        self.load()
