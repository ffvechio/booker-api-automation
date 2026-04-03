"""
============================================================
config/configuracoes.py
Módulo central de configurações do projeto de automação.
Carrega variáveis de ambiente e expõe constantes reutilizáveis.
============================================================
"""

import os
from dotenv import load_dotenv

# Carrega as variáveis do arquivo .env para o ambiente
load_dotenv()


class Configuracoes:
    """
    Classe que centraliza todas as configurações do projeto.
    Utiliza variáveis de ambiente para evitar hardcode de valores sensíveis.
    """

    # URL base da API — lida do arquivo .env ou usa o valor padrão
    URL_BASE: str = os.getenv("URL_BASE", "https://restful-booker.herokuapp.com")

    # Credenciais do usuário administrador para geração de token
    USUARIO_ADMIN: str = os.getenv("USUARIO_ADMIN", "admin")
    SENHA_ADMIN: str = os.getenv("SENHA_ADMIN", "password123")

    # Tempo máximo de espera por resposta da API (em segundos)
    TIMEOUT_REQUISICAO: int = int(os.getenv("TIMEOUT_REQUISICAO", "30"))

    # Ambiente atual de execução
    AMBIENTE: str = os.getenv("AMBIENTE", "local")

    # -------------------------------------------------------
    # Endpoints da API (caminhos relativos à URL_BASE)
    # -------------------------------------------------------
    ENDPOINT_AUTH: str = "/auth"
    ENDPOINT_BOOKING: str = "/booking"
    ENDPOINT_PING: str = "/ping"

    # -------------------------------------------------------
    # Headers padrão utilizados nas requisições
    # -------------------------------------------------------
    HEADERS_PADRAO: dict = {
        "Content-Type": "application/json",
        "Accept": "application/json",
    }

    # -------------------------------------------------------
    # Dados de reserva válidos usados como base nos testes
    # -------------------------------------------------------
    PAYLOAD_RESERVA_VALIDA: dict = {
        "firstname": "João",
        "lastname": "Silva",
        "totalprice": 350,
        "depositpaid": True,
        "bookingdates": {
            "checkin": "2025-06-01",
            "checkout": "2025-06-10",
        },
        "additionalneeds": "Café da manhã",
    }
