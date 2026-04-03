"""
============================================================
utils/cliente_http.py
Camada de abstração para todas as requisições HTTP do projeto.
Centraliza configurações de timeout, headers e log de chamadas.
============================================================
"""

import logging
import requests
from config.configuracoes import Configuracoes

# Instância do logger para registrar detalhes das chamadas HTTP
logger = logging.getLogger(__name__)


class ClienteHttp:
    """
    Cliente HTTP genérico que encapsula as chamadas ao requests.
    Garante que timeout, headers padrão e logs sejam aplicados
    de forma consistente em todos os testes.
    """

    def __init__(self, token: str = None):
        """
        Inicializa o cliente com os headers base da configuração.

        Args:
            token: Token de autenticação opcional para requisições protegidas.
        """
        # Copia os headers padrão para não modificar o original
        self.headers = Configuracoes.HEADERS_PADRAO.copy()

        # Adiciona o cookie de autenticação se um token for fornecido
        if token:
            self.headers["Cookie"] = f"token={token}"

        self.url_base = Configuracoes.URL_BASE
        self.timeout = Configuracoes.TIMEOUT_REQUISICAO

    def get(self, endpoint: str, parametros: dict = None) -> requests.Response:
        """
        Executa uma requisição GET na API.

        Args:
            endpoint: Caminho relativo do recurso (ex: '/booking/1').
            parametros: Dicionário com query parameters opcionais.

        Returns:
            Objeto Response com status code, headers e body da resposta.
        """
        url_completa = f"{self.url_base}{endpoint}"
        logger.info(f"GET {url_completa} | params={parametros}")

        resposta = requests.get(
            url_completa,
            headers=self.headers,
            params=parametros,
            timeout=self.timeout,
        )
        self._registrar_resposta(resposta)
        return resposta

    def post(self, endpoint: str, payload: dict) -> requests.Response:
        """
        Executa uma requisição POST na API.

        Args:
            endpoint: Caminho relativo do recurso.
            payload: Dicionário com o corpo da requisição.

        Returns:
            Objeto Response com status code, headers e body da resposta.
        """
        url_completa = f"{self.url_base}{endpoint}"
        logger.info(f"POST {url_completa} | payload={payload}")

        resposta = requests.post(
            url_completa,
            json=payload,
            headers=self.headers,
            timeout=self.timeout,
        )
        self._registrar_resposta(resposta)
        return resposta

    def put(self, endpoint: str, payload: dict) -> requests.Response:
        """
        Executa uma requisição PUT na API (atualização completa do recurso).

        Args:
            endpoint: Caminho relativo do recurso com ID (ex: '/booking/1').
            payload: Dicionário com todos os campos do recurso a atualizar.

        Returns:
            Objeto Response com status code, headers e body da resposta.
        """
        url_completa = f"{self.url_base}{endpoint}"
        logger.info(f"PUT {url_completa} | payload={payload}")

        resposta = requests.put(
            url_completa,
            json=payload,
            headers=self.headers,
            timeout=self.timeout,
        )
        self._registrar_resposta(resposta)
        return resposta

    def patch(self, endpoint: str, payload: dict) -> requests.Response:
        """
        Executa uma requisição PATCH na API (atualização parcial do recurso).

        Args:
            endpoint: Caminho relativo do recurso com ID.
            payload: Dicionário com apenas os campos que serão atualizados.

        Returns:
            Objeto Response com status code, headers e body da resposta.
        """
        url_completa = f"{self.url_base}{endpoint}"
        logger.info(f"PATCH {url_completa} | payload={payload}")

        resposta = requests.patch(
            url_completa,
            json=payload,
            headers=self.headers,
            timeout=self.timeout,
        )
        self._registrar_resposta(resposta)
        return resposta

    def delete(self, endpoint: str) -> requests.Response:
        """
        Executa uma requisição DELETE na API para remover um recurso.

        Args:
            endpoint: Caminho relativo do recurso com ID (ex: '/booking/1').

        Returns:
            Objeto Response com status code da operação.
        """
        url_completa = f"{self.url_base}{endpoint}"
        logger.info(f"DELETE {url_completa}")

        resposta = requests.delete(
            url_completa,
            headers=self.headers,
            timeout=self.timeout,
        )
        self._registrar_resposta(resposta)
        return resposta

    def _registrar_resposta(self, resposta: requests.Response) -> None:
        """
        Método interno que registra no log os detalhes da resposta recebida.
        Facilita o diagnóstico de falhas durante a execução dos testes.

        Args:
            resposta: Objeto Response retornado pela requisição HTTP.
        """
        logger.info(
            f"Resposta → status={resposta.status_code} | "
            f"tempo={resposta.elapsed.total_seconds():.2f}s"
        )
