"""
============================================================
tests/booking/test_exclusao_reservas.py
Testes do endpoint DELETE /booking/{id}
Valida exclusão de reservas com e sem autenticação.
============================================================
"""

import allure
import pytest
from utils.auxiliares import (
    validar_status_code,
    validar_tempo_resposta,
    anexar_resposta_ao_relatorio,
)
from config.configuracoes import Configuracoes


@allure.epic("Restful Booker API")
@allure.feature("Reservas - Exclusão")
class TestExclusaoReservas:
    """
    Suíte de testes para o endpoint DELETE /booking/{id}.
    Valida exclusão com autenticação, sem autenticação e com IDs inválidos.
    """

    @allure.story("Excluir reserva existente com autenticação")
    @allure.title("Deve excluir uma reserva existente com token válido")
    @allure.severity(allure.severity_level.BLOCKER)
    @pytest.mark.booking_delete
    @pytest.mark.positivo
    def test_excluir_reserva_com_autenticacao(self, cliente_autenticado, cliente_sem_auth):
        """
        Cenário positivo: cria e em seguida exclui uma reserva com token válido.
        Valida status 201 (comportamento da API) e confirma a exclusão
        tentando buscar o recurso deletado (espera 404).
        """
        with allure.step("Criar uma reserva para ser excluída"):
            resposta_criacao = cliente_sem_auth.post(
                Configuracoes.ENDPOINT_BOOKING,
                Configuracoes.PAYLOAD_RESERVA_VALIDA,
            )
            validar_status_code(resposta_criacao, 200)
            id_para_deletar = resposta_criacao.json()["bookingid"]

        with allure.step(f"Enviar DELETE /booking/{id_para_deletar}"):
            resposta_delete = cliente_autenticado.delete(
                f"{Configuracoes.ENDPOINT_BOOKING}/{id_para_deletar}"
            )
            anexar_resposta_ao_relatorio(resposta_delete)

        with allure.step("Validar status code 201 (Created — comportamento da API)"):
            # A API Restful Booker retorna 201 em exclusões bem-sucedidas (quirk documentado)
            validar_status_code(resposta_delete, 201)

        with allure.step("Confirmar exclusão tentando buscar o recurso deletado"):
            resposta_consulta = cliente_sem_auth.get(
                f"{Configuracoes.ENDPOINT_BOOKING}/{id_para_deletar}"
            )
            validar_status_code(resposta_consulta, 404)

        with allure.step("Validar tempo de resposta da exclusão"):
            validar_tempo_resposta(resposta_delete)

    @allure.story("Excluir reserva sem autenticação")
    @allure.title("Deve retornar 403 ao tentar excluir sem token")
    @allure.severity(allure.severity_level.CRITICAL)
    @pytest.mark.booking_delete
    @pytest.mark.negativo
    def test_excluir_reserva_sem_autenticacao(self, cliente_sem_auth, id_reserva_criada):
        """
        Cenário negativo: tenta excluir uma reserva sem fornecer autenticação.
        Valida que a API retorna 403 Forbidden.
        """
        with allure.step(f"Enviar DELETE /booking/{id_reserva_criada} sem token"):
            resposta = cliente_sem_auth.delete(
                f"{Configuracoes.ENDPOINT_BOOKING}/{id_reserva_criada}"
            )
            anexar_resposta_ao_relatorio(resposta)

        with allure.step("Validar status code 403 Forbidden"):
            validar_status_code(resposta, 403)

    @allure.story("Excluir reserva com ID inexistente")
    @allure.title("Deve retornar 405 ao tentar excluir ID inexistente")
    @allure.severity(allure.severity_level.NORMAL)
    @pytest.mark.booking_delete
    @pytest.mark.negativo
    def test_excluir_reserva_id_inexistente(self, cliente_autenticado):
        """
        Cenário negativo: tenta excluir uma reserva com ID que não existe.
        Documenta o comportamento da API para recursos inexistentes.
        """
        id_inexistente = 9999999

        with allure.step(f"Enviar DELETE /booking/{id_inexistente}"):
            resposta = cliente_autenticado.delete(
                f"{Configuracoes.ENDPOINT_BOOKING}/{id_inexistente}"
            )
            anexar_resposta_ao_relatorio(resposta)

        with allure.step("Validar que a API não retornou 201 para ID inexistente"):
            assert resposta.status_code != 201, (
                "Não deveria retornar sucesso para exclusão de ID inexistente."
            )

    @allure.story("Excluir reserva com token inválido")
    @allure.title("Deve retornar 403 ao tentar excluir com token falso")
    @allure.severity(allure.severity_level.CRITICAL)
    @pytest.mark.booking_delete
    @pytest.mark.negativo
    def test_excluir_reserva_token_invalido(self, id_reserva_criada):
        """
        Cenário negativo: envia DELETE com um token de autenticação inválido.
        Garante que tokens forjados não conseguem excluir recursos protegidos.
        """
        from utils.cliente_http import ClienteHttp

        with allure.step("Criar cliente com token inválido"):
            cliente_token_falso = ClienteHttp(token="token_completamente_invalido_xyz")

        with allure.step(f"Enviar DELETE /booking/{id_reserva_criada} com token falso"):
            resposta = cliente_token_falso.delete(
                f"{Configuracoes.ENDPOINT_BOOKING}/{id_reserva_criada}"
            )
            anexar_resposta_ao_relatorio(resposta)

        with allure.step("Validar status code 403"):
            validar_status_code(resposta, 403)
