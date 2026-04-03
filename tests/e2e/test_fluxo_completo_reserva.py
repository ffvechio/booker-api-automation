"""
============================================================
tests/e2e/test_fluxo_completo_reserva.py
Testes End-to-End de fluxo completo de reserva.
Simula o ciclo de vida real: autenticar → criar → consultar
→ atualizar → verificar → excluir → confirmar exclusão.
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
from schemas.schema_reserva import (
    SCHEMA_TOKEN_AUTH,
    SCHEMA_CRIACAO_RESERVA,
    SCHEMA_DETALHE_RESERVA,
)
from config.configuracoes import Configuracoes


@allure.epic("Restful Booker API")
@allure.feature("Fluxo Completo E2E")
class TestFluxoCompletoReserva:
    """
    Suíte de testes End-to-End que simula o ciclo de vida completo de uma reserva.
    Cada teste desta classe representa um fluxo real de uso da API.
    """

    @allure.story("Fluxo completo: CRUD de reserva")
    @allure.title("Deve executar o ciclo completo: criar → ler → atualizar → deletar")
    @allure.severity(allure.severity_level.BLOCKER)
    @pytest.mark.e2e
    @pytest.mark.positivo
    def test_ciclo_vida_completo_reserva(self):
        """
        Teste E2E que percorre todo o ciclo de vida de uma reserva:
        1. Autenticar e obter token
        2. Criar nova reserva
        3. Consultar a reserva criada
        4. Atualizar completamente com PUT
        5. Atualizar parcialmente com PATCH
        6. Excluir a reserva
        7. Confirmar que a reserva foi removida (404)
        """

        # ----------------------------------------------------------
        # PASSO 1: Autenticação
        # ----------------------------------------------------------
        with allure.step("1️⃣ Autenticar para obter token de sessão"):
            cliente_publico = ClienteHttp()
            payload_login = {
                "username": Configuracoes.USUARIO_ADMIN,
                "password": Configuracoes.SENHA_ADMIN,
            }
            resposta_auth = cliente_publico.post(Configuracoes.ENDPOINT_AUTH, payload_login)
            anexar_resposta_ao_relatorio(resposta_auth)

            validar_status_code(resposta_auth, 200)
            validar_schema_json(resposta_auth.json(), SCHEMA_TOKEN_AUTH)

            token_sessao = resposta_auth.json()["token"]
            assert token_sessao, "Token de sessão não pode estar vazio."

            # Cria clientes para uso nas próximas etapas
            cliente_autenticado = ClienteHttp(token=token_sessao)

        # ----------------------------------------------------------
        # PASSO 2: Criação da reserva
        # ----------------------------------------------------------
        with allure.step("2️⃣ Criar nova reserva com dados válidos"):
            payload_reserva = {
                "firstname": "Lucas",
                "lastname": "Ferreira",
                "totalprice": 500,
                "depositpaid": True,
                "bookingdates": {
                    "checkin": "2025-07-01",
                    "checkout": "2025-07-07",
                },
                "additionalneeds": "Berço extra",
            }

            resposta_criacao = cliente_publico.post(
                Configuracoes.ENDPOINT_BOOKING, payload_reserva
            )
            anexar_resposta_ao_relatorio(resposta_criacao)

            validar_status_code(resposta_criacao, 200)
            validar_schema_json(resposta_criacao.json(), SCHEMA_CRIACAO_RESERVA)

            id_reserva = resposta_criacao.json()["bookingid"]
            assert id_reserva > 0, "ID da reserva deve ser positivo."

            allure.attach(
                body=str(id_reserva),
                name="ID da Reserva Criada",
                attachment_type=allure.attachment_type.TEXT,
            )

        # ----------------------------------------------------------
        # PASSO 3: Consulta da reserva criada
        # ----------------------------------------------------------
        with allure.step("3️⃣ Consultar os detalhes da reserva recém-criada"):
            resposta_consulta = cliente_publico.get(
                f"{Configuracoes.ENDPOINT_BOOKING}/{id_reserva}"
            )
            anexar_resposta_ao_relatorio(resposta_consulta)

            validar_status_code(resposta_consulta, 200)
            validar_schema_json(resposta_consulta.json(), SCHEMA_DETALHE_RESERVA)

            dados_reserva = resposta_consulta.json()
            assert dados_reserva["firstname"] == payload_reserva["firstname"]
            assert dados_reserva["totalprice"] == payload_reserva["totalprice"]

        # ----------------------------------------------------------
        # PASSO 4: Atualização completa com PUT
        # ----------------------------------------------------------
        with allure.step("4️⃣ Atualizar completamente a reserva via PUT"):
            payload_atualizado = {
                "firstname": "Lucas",
                "lastname": "Ferreira Atualizado",
                "totalprice": 750,
                "depositpaid": False,
                "bookingdates": {
                    "checkin": "2025-07-10",
                    "checkout": "2025-07-15",
                },
                "additionalneeds": "Café da manhã e jantar",
            }

            resposta_put = cliente_autenticado.put(
                f"{Configuracoes.ENDPOINT_BOOKING}/{id_reserva}",
                payload_atualizado,
            )
            anexar_resposta_ao_relatorio(resposta_put)

            validar_status_code(resposta_put, 200)
            dados_atualizados = resposta_put.json()
            assert dados_atualizados["lastname"] == payload_atualizado["lastname"]
            assert dados_atualizados["totalprice"] == payload_atualizado["totalprice"]

        # ----------------------------------------------------------
        # PASSO 5: Atualização parcial com PATCH
        # ----------------------------------------------------------
        with allure.step("5️⃣ Atualizar parcialmente o preço via PATCH"):
            novo_preco = 900
            resposta_patch = cliente_autenticado.patch(
                f"{Configuracoes.ENDPOINT_BOOKING}/{id_reserva}",
                {"totalprice": novo_preco},
            )
            anexar_resposta_ao_relatorio(resposta_patch)

            validar_status_code(resposta_patch, 200)
            assert resposta_patch.json()["totalprice"] == novo_preco

        # ----------------------------------------------------------
        # PASSO 6: Exclusão da reserva
        # ----------------------------------------------------------
        with allure.step("6️⃣ Excluir a reserva criada"):
            resposta_delete = cliente_autenticado.delete(
                f"{Configuracoes.ENDPOINT_BOOKING}/{id_reserva}"
            )
            anexar_resposta_ao_relatorio(resposta_delete)

            validar_status_code(resposta_delete, 201)

        # ----------------------------------------------------------
        # PASSO 7: Confirmação da exclusão
        # ----------------------------------------------------------
        with allure.step("7️⃣ Confirmar que a reserva foi removida (GET deve retornar 404)"):
            resposta_confirmacao = cliente_publico.get(
                f"{Configuracoes.ENDPOINT_BOOKING}/{id_reserva}"
            )
            anexar_resposta_ao_relatorio(resposta_confirmacao)

            validar_status_code(resposta_confirmacao, 404)

    @allure.story("Fluxo de saúde da API")
    @allure.title("Deve verificar que a API está disponível via endpoint de ping")
    @allure.severity(allure.severity_level.BLOCKER)
    @pytest.mark.e2e
    @pytest.mark.smoke
    def test_saude_api(self):
        """
        Teste de smoke que verifica se a API está disponível e respondendo.
        Ideal para ser o primeiro teste executado no pipeline de CI/CD.
        """
        with allure.step("Enviar GET /ping para verificar saúde da API"):
            cliente = ClienteHttp()
            resposta = cliente.get(Configuracoes.ENDPOINT_PING)
            anexar_resposta_ao_relatorio(resposta)

        with allure.step("Validar que a API respondeu com status 201"):
            validar_status_code(resposta, 201)

        with allure.step("Validar tempo de resposta do ping"):
            validar_tempo_resposta(resposta, tempo_maximo_segundos=5.0)

    @allure.story("Fluxo negativo: operações proibidas sem autenticação")
    @allure.title("Deve bloquear todas as operações protegidas sem token")
    @allure.severity(allure.severity_level.CRITICAL)
    @pytest.mark.e2e
    @pytest.mark.negativo
    def test_fluxo_acesso_negado_sem_token(self):
        """
        Teste E2E negativo que verifica o bloqueio de todas as operações
        que exigem autenticação quando nenhum token é fornecido.
        Garante que a API protege corretamente seus recursos sensíveis.
        """
        cliente_sem_token = ClienteHttp()

        with allure.step("1️⃣ Criar reserva base para os testes negativos"):
            resposta_criacao = cliente_sem_token.post(
                Configuracoes.ENDPOINT_BOOKING,
                Configuracoes.PAYLOAD_RESERVA_VALIDA,
            )
            validar_status_code(resposta_criacao, 200)
            id_reserva = resposta_criacao.json()["bookingid"]

        with allure.step("2️⃣ Tentar PUT sem autenticação — espera 403"):
            resposta_put = cliente_sem_token.put(
                f"{Configuracoes.ENDPOINT_BOOKING}/{id_reserva}",
                Configuracoes.PAYLOAD_RESERVA_VALIDA,
            )
            validar_status_code(resposta_put, 403)

        with allure.step("3️⃣ Tentar PATCH sem autenticação — espera 403"):
            resposta_patch = cliente_sem_token.patch(
                f"{Configuracoes.ENDPOINT_BOOKING}/{id_reserva}",
                {"firstname": "Tentativa"},
            )
            validar_status_code(resposta_patch, 403)

        with allure.step("4️⃣ Tentar DELETE sem autenticação — espera 403"):
            resposta_delete = cliente_sem_token.delete(
                f"{Configuracoes.ENDPOINT_BOOKING}/{id_reserva}"
            )
            validar_status_code(resposta_delete, 403)

        with allure.step("5️⃣ Limpar: excluir reserva criada com token válido"):
            # Obtém token para limpeza do recurso criado
            resposta_auth = cliente_sem_token.post(
                Configuracoes.ENDPOINT_AUTH,
                {
                    "username": Configuracoes.USUARIO_ADMIN,
                    "password": Configuracoes.SENHA_ADMIN,
                },
            )
            token = resposta_auth.json().get("token", "")
            cliente_auth = ClienteHttp(token=token)
            cliente_auth.delete(f"{Configuracoes.ENDPOINT_BOOKING}/{id_reserva}")
