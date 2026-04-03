"""
============================================================
tests/conftest.py
Arquivo central de fixtures do Pytest.
Define recursos compartilhados entre todos os módulos de teste.
============================================================
"""

import pytest
import allure
from utils.cliente_http import ClienteHttp
from config.configuracoes import Configuracoes


# ============================================================
# Fixtures de infraestrutura HTTP
# ============================================================

@pytest.fixture(scope="session")
def cliente_sem_auth() -> ClienteHttp:
    """
    Fixture que retorna um cliente HTTP sem autenticação.
    Utilizado em testes de endpoints públicos e cenários negativos
    onde a ausência de token deve gerar erro.
    Escopo 'session': criado uma única vez por sessão de testes.
    """
    return ClienteHttp()


@pytest.fixture(scope="session")
def token_autenticacao() -> str:
    """
    Fixture que realiza login na API e retorna o token de sessão.
    O token é gerado uma única vez e compartilhado entre todos os testes
    que precisam de autenticação (escopo 'session').

    Returns:
        Token de autenticação em formato string.
    """
    cliente = ClienteHttp()
    payload_login = {
        "username": Configuracoes.USUARIO_ADMIN,
        "password": Configuracoes.SENHA_ADMIN,
    }
    resposta = cliente.post(Configuracoes.ENDPOINT_AUTH, payload_login)

    # Garante que o login foi bem-sucedido antes de prosseguir
    assert resposta.status_code == 200, (
        f"Falha ao obter token de autenticação. "
        f"Status: {resposta.status_code} | Body: {resposta.text}"
    )

    token = resposta.json().get("token")
    assert token, "Token não encontrado na resposta de autenticação."
    return token


@pytest.fixture(scope="session")
def cliente_autenticado(token_autenticacao: str) -> ClienteHttp:
    """
    Fixture que retorna um cliente HTTP já configurado com token de auth.
    Utilizado em todos os testes que exigem autenticação (PUT, PATCH, DELETE).
    Escopo 'session': reutiliza o mesmo token durante toda a sessão.

    Args:
        token_autenticacao: Token obtido pela fixture acima.

    Returns:
        Instância de ClienteHttp com header de autenticação configurado.
    """
    return ClienteHttp(token=token_autenticacao)


# ============================================================
# Fixtures de dados de reserva
# ============================================================

@pytest.fixture(scope="function")
def id_reserva_criada(cliente_sem_auth: ClienteHttp) -> int:
    """
    Fixture que cria uma nova reserva antes de cada teste e a remove ao final.
    Garante isolamento entre testes que precisam de um ID válido de reserva.
    Escopo 'function': cada teste recebe sua própria reserva isolada.

    Args:
        cliente_sem_auth: Cliente HTTP sem autenticação (POST /booking é público).

    Returns:
        ID inteiro da reserva criada.
    """
    # Cria a reserva usando o payload padrão das configurações
    resposta = cliente_sem_auth.post(
        Configuracoes.ENDPOINT_BOOKING,
        Configuracoes.PAYLOAD_RESERVA_VALIDA,
    )
    assert resposta.status_code == 200, (
        f"Falha ao criar reserva na fixture. Status: {resposta.status_code}"
    )

    id_reserva = resposta.json()["bookingid"]
    yield id_reserva

    # Teardown: remove a reserva criada para manter ambiente limpo
    # Usa um cliente autenticado para poder deletar
    cliente_auth = ClienteHttp(token=_obter_token())
    cliente_auth.delete(f"{Configuracoes.ENDPOINT_BOOKING}/{id_reserva}")


def _obter_token() -> str:
    """
    Função auxiliar privada para obter token dentro da fixture de teardown.
    Isolada para não depender de fixture em contexto de cleanup.

    Returns:
        Token de autenticação em formato string.
    """
    cliente = ClienteHttp()
    payload = {
        "username": Configuracoes.USUARIO_ADMIN,
        "password": Configuracoes.SENHA_ADMIN,
    }
    resposta = cliente.post(Configuracoes.ENDPOINT_AUTH, payload)
    return resposta.json().get("token", "")


# ============================================================
# Hooks do Pytest para integração com Allure
# ============================================================

@pytest.hookimpl(hookwrapper=True)
def pytest_runtest_makereport(item, call):
    """
    Hook que captura o resultado de cada teste e anexa informações extras
    ao relatório Allure em caso de falha — facilita o diagnóstico.
    """
    resultado = yield
    relatorio = resultado.get_result()

    # Apenas executa na fase de 'call' (execução do teste em si)
    if relatorio.when == "call" and relatorio.failed:
        allure.attach(
            body=str(relatorio.longreprtext),
            name="Detalhes da Falha",
            attachment_type=allure.attachment_type.TEXT,
        )
