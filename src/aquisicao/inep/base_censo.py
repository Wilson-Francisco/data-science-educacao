import abc
import os
import typing
import urllib
import zipfile
from pathlib import Path

import pandas as pd
import requests
from bs4 import BeautifulSoup

from src.aquisicao.inep.base_inep import BaseINEPETL
from src.utils.web import download_dados_web

class BaseCensoEscolarETL(BaseINEPETL, abc.ABC):
    """
    Classe que estrutura como qualquer objeto do ETL deve funcionar
    para baixar os dados do CensoEscolar
    """
    caminho_entrada: Path
    caminho_saida: Path
    _dados_entrada: typing.Dict[str, pd.DataFrame]
    _dados_saida: typing.Dict[str, pd.DataFrame]

    _tabela: str

    def __init__(self, entrada: str, saida: str, tabela: str, criar_caminho: bool = True) -> None:
        """
        Instancia o objeto de ETL do Censo Escolar

        :param entrada: String com caminho para pasta de entrada
        :param saida: String com caminho para pasta de saida
        :param tabela: Tabela do censo escolara ser processada
        :param criar_caminho: flag indicando se devemos criar os caminhos
        """

        super().__init__(entrada, saida,"censo-escolar", criar_caminho)

        self._tabela = tabela



    def extract(self) -> None:
        """
        Extrai os dados do objeto
        """

        # Realiza download os dados do censo
        self.download_conteudo()


        # Carrega as tabelas de interesse
        for arq in self.ler_pagina_inep():
            with zipfile.ZipFile(arq) as arq_zip:
                nome_zip = [arq for arq in arq_zip.namelist() if self._tabela in arq][0]
                self._dados_entrada[arq] = pd.read_csv(arq_zip.open(nome_zip), encoding="latin-1", sep=";")



    @abc.abstractmethod
    def transform(self) -> None:
        """
        Transforma os dados e os adequa para os formatos de saida de interesse
        """
        pass

