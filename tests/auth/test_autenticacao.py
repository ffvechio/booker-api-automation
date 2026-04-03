"""
============================================================
tests/auth/test_autenticacao.py
Testes do endpoint POST /auth
Valida geração de token, cenários positivos e negativos.
============================================================
"""

import allure
import pytest
from utils.cliente_http import ClienteHttp
from utils.auxiliares import (
    validar_status_code,
    validar_schema_json,
    validar_campo_presente,
    validar_tempo_resposta,
    anexar_resposta_ao_relatorio,
)
from schemas.schema_reserva import SCHEMA_TOKEN_AUTH
from config.configuracoes import Configuracoes


@allure.epic("Restful Booker API")
@allure.feature("Autenticação")
class TestAutenticacao:
    """
    Suíte de testes para o endpoint de autenticação POST /auth.
    Cobre cenários positivos e negativos de geração de token.
    """

    @allure.story("Login com credenciais válidas")
    @allure.title("Deve retornar token válido com credenciais corretas")
    @allure.severity(allure.severity_level.BLOCKER)
    @pytest.mark.auth
    @pytest.mark.positivo
    @pytest.mark.smoke
    def test_autenticacao_credenciais_validas(self, cliente_sem_auth):
        """
        Cenário positivo: autentica com usuário e senha válidos.
        Verifica que o token é retornado com status 200 e schema correto.
        """
        with allure.step("Preparar payload com credenciais válidas"):
            payload_login = {
                "username": Configuracoes.USUARIO_ADMIN,
                "password": Configuracoes.SENHA_ADMIN,
            }

        with allure.step("Enviar requisição POST /auth"):
            resposta = cliente_sem_auth.post(Configuracoes.ENDPOINT_AUTH, payload_login)
            anexar_resposta_ao_relatorio(resposta)

        with allure.step("Validar status code 200"):
            validar_status_code(resposta, 200)

        with allure.step("Validar schema JSON do token"):
            validar_schema_json(resposta.json(), SCHEMA_TOKEN_AUTH)

        with allure.step("Validar que o campo 'token' está presente e não vazio"):
            dados = resposta.json()
            validar_campo_presente(dados, "token")
            assert len(dados["token"]) > 0, "Token retornado está vazio."

        with allure.step("Validar tempo de resposta aceitável"):
            validar_tempo_resposta(resposta, tempo_maximo_segundos=5.0)

    @allure.story("Login com senha incorreta")
    @allure.title("Deve retornar 'Bad credentials' com senha incorreta")
    @allure.severity(allure.severity_level.CRITICAL)
    @pytest.mark.auth
    @pytest.mark.negativo
    def test_autenticacao_senha_incorreta(self, cliente_sem_auth):
        """
        Cenário negativo: tenta autenticar com senha inválida.
        A API retorna status 200 mas com mensagem de erro no body.
        Comportamento documentado da API Restful Booker.
        """
        with allure.step("Preparar payload com senha incorreta"):
            payload_invalido = {
                "username": Configuracoes.USUARIO_ADMIN,
                "password": "senha_errada_123",
            }

        with allure.step("Enviar requisição POST /auth"):
            resposta = cliente_sem_auth.post(Configuracoes.ENDPOINT_AUTH, payload_invalido)
            anexar_resposta_ao_relatorio(resposta)

        with allure.step("Validar que a API retorna mensagem de credenciais inválidas"):
            # A API retorna 200 mas com reason=Bad credentials ao invés de token
            dados = resposta.json()
            assert "reason" in dados, (
                "Esperava campo 'reason' na resposta de credenciais inválidas."
            )
            assert dados["reason"] == "Bad credentials", (
                f"Mensagem de erro inesperada: {dados['reason']}"
            )

    @allure.story("Login com usuário inexistente")
    @allure.title("Deve retornar 'Bad credentials' com usuário inexistente")
    @allure.severity(allure.severity_level.NORMAL)
    @pytest.mark.auth
    @pytest.mark.negativo
    def test_autenticacao_usuario_inexistente(self, cliente_sem_auth):
        """
        Cenário negativo: tenta autenticar com usuário que não existe.
        Verifica que a API rejeita corretamente o acesso.
        """
        with allure.step("Preparar payload com usuário inexistente"):
            payload_invalido = {
                "username": "usuario_que_nao_existe",
                "password": "qualquer_senha",
            }

        with allure.step("Enviar requisição POST /auth"):
            resposta = cliente_sem_auth.post(Configuracoes.ENDPOINT_AUTH, payload_invalido)
            anexar_resposta_ao_relatorio(resposta)

        with allure.step("Validar mensagem de erro no body"):
            dados = resposta.json()
            assert "reason" in dados, "Campo 'reason' ausente na resposta."
            assert dados["reason"] == "Bad credentials"

    @allure.story("Login com payload vazio")
    @allure.title("Deve rejeitar autenticação com body vazio")
    @allure.severity(allure.severity_level.NORMAL)
    @pytest.mark.auth
    @pytest.mark.negativo
    def test_autenticacao_payload_vazio(self, cliente_sem_auth):
        """
        Cenário negativo: envia requisição de login sem corpo.
        Verifica que a API não gera token em situações inválidas.
        """
        with allure.step("Enviar requisição POST /auth com payload vazio"):
            resposta = cliente_sem_auth.post(Configuracoes.ENDPOINT_AUTH, {})
            anexar_resposta_ao_relatorio(resposta)

        with allure.step("Validar que nenhum token foi retornado"):
            dados = resposta.json()
            assert "token" not in dados, (
                "Token não deveria ser retornado com payload vazio."
            )
