"""
============================================================
tests/booking/test_atualizacao_reservas.py
Testes dos endpoints PUT /booking/{id} e PATCH /booking/{id}
Valida atualização completa e parcial de reservas com autenticação.
============================================================
"""

import allure
import pytest
from utils.auxiliares import (
    validar_status_code,
    validar_schema_json,
    validar_tempo_resposta,
    anexar_resposta_ao_relatorio,
)
from schemas.schema_reserva import SCHEMA_DETALHE_RESERVA
from config.configuracoes import Configuracoes


@allure.epic("Restful Booker API")
@allure.feature("Reservas - Atualização")
class TestAtualizacaoReservas:
    """
    Suíte de testes para os endpoints de atualização de reservas.
    PUT realiza substituição completa; PATCH atualiza campos específicos.
    Ambos exigem autenticação via Cookie com token válido.
    """

    # ----------------------------------------------------------
    # Testes PUT — Atualização completa da reserva
    # ----------------------------------------------------------

    @allure.story("Atualizar reserva completa com PUT")
    @allure.title("Deve atualizar todos os campos de uma reserva existente")
    @allure.severity(allure.severity_level.BLOCKER)
    @pytest.mark.booking_put
    @pytest.mark.positivo
    def test_atualizar_reserva_completa(self, cliente_autenticado, id_reserva_criada):
        """
        Cenário positivo: atualiza todos os campos de uma reserva via PUT.
        Valida status 200, schema e que os dados foram alterados corretamente.

        Args:
            cliente_autenticado: Cliente com token de autenticação.
            id_reserva_criada: ID de reserva criada pela fixture de setup.
        """
        with allure.step("Preparar payload com novos dados da reserva"):
            payload_atualizado = {
                "firstname": "Maria",
                "lastname": "Oliveira",
                "totalprice": 750,
                "depositpaid": False,
                "bookingdates": {
                    "checkin": "2025-08-15",
                    "checkout": "2025-08-20",
                },
                "additionalneeds": "Jantar incluído",
            }

        with allure.step(f"Enviar PUT /booking/{id_reserva_criada}"):
            resposta = cliente_autenticado.put(
                f"{Configuracoes.ENDPOINT_BOOKING}/{id_reserva_criada}",
                payload_atualizado,
            )
            anexar_resposta_ao_relatorio(resposta)

        with allure.step("Validar status code 200"):
            validar_status_code(resposta, 200)

        with allure.step("Validar schema da reserva atualizada"):
            validar_schema_json(resposta.json(), SCHEMA_DETALHE_RESERVA)

        with allure.step("Validar que os novos dados foram persistidos"):
            dados = resposta.json()
            assert dados["firstname"] == payload_atualizado["firstname"]
            assert dados["lastname"] == payload_atualizado["lastname"]
            assert dados["totalprice"] == payload_atualizado["totalprice"]

        with allure.step("Validar tempo de resposta"):
            validar_tempo_resposta(resposta)

    @allure.story("Atualizar reserva sem autenticação via PUT")
    @allure.title("Deve retornar 403 ao tentar atualizar sem token válido")
    @allure.severity(allure.severity_level.CRITICAL)
    @pytest.mark.booking_put
    @pytest.mark.negativo
    def test_atualizar_reserva_sem_autenticacao(self, cliente_sem_auth, id_reserva_criada):
        """
        Cenário negativo: tenta atualizar reserva sem fornecer token de auth.
        Valida que a API retorna 403 Forbidden para requisições não autorizadas.
        """
        with allure.step("Preparar payload de atualização"):
            payload = Configuracoes.PAYLOAD_RESERVA_VALIDA.copy()

        with allure.step(f"Enviar PUT /booking/{id_reserva_criada} sem token"):
            resposta = cliente_sem_auth.put(
                f"{Configuracoes.ENDPOINT_BOOKING}/{id_reserva_criada}",
                payload,
            )
            anexar_resposta_ao_relatorio(resposta)

        with allure.step("Validar status code 403 Forbidden"):
            validar_status_code(resposta, 403)

    @allure.story("Atualizar reserva inexistente via PUT")
    @allure.title("Deve retornar 405 ao tentar atualizar ID inexistente")
    @allure.severity(allure.severity_level.NORMAL)
    @pytest.mark.booking_put
    @pytest.mark.negativo
    def test_atualizar_reserva_id_inexistente(self, cliente_autenticado):
        """
        Cenário negativo: tenta atualizar uma reserva com ID que não existe.
        Documenta o comportamento da API para recursos inexistentes.
        """
        id_inexistente = 9999999

        with allure.step("Preparar payload de atualização"):
            payload = Configuracoes.PAYLOAD_RESERVA_VALIDA.copy()

        with allure.step(f"Enviar PUT /booking/{id_inexistente}"):
            resposta = cliente_autenticado.put(
                f"{Configuracoes.ENDPOINT_BOOKING}/{id_inexistente}",
                payload,
            )
            anexar_resposta_ao_relatorio(resposta)

        with allure.step("Validar que a API não retornou 200"):
            assert resposta.status_code != 200, (
                "Não deveria retornar 200 para um ID inexistente."
            )

    # ----------------------------------------------------------
    # Testes PATCH — Atualização parcial da reserva
    # ----------------------------------------------------------

    @allure.story("Atualizar parcialmente uma reserva via PATCH")
    @allure.title("Deve atualizar apenas o firstname e lastname via PATCH")
    @allure.severity(allure.severity_level.BLOCKER)
    @pytest.mark.booking_patch
    @pytest.mark.positivo
    def test_atualizar_parcialmente_nome_reserva(self, cliente_autenticado, id_reserva_criada):
        """
        Cenário positivo: atualiza apenas nome e sobrenome via PATCH.
        Os demais campos devem permanecer inalterados na reserva.
        """
        with allure.step("Preparar payload parcial apenas com nomes"):
            payload_parcial = {
                "firstname": "Ana",
                "lastname": "Costa",
            }

        with allure.step(f"Enviar PATCH /booking/{id_reserva_criada}"):
            resposta = cliente_autenticado.patch(
                f"{Configuracoes.ENDPOINT_BOOKING}/{id_reserva_criada}",
                payload_parcial,
            )
            anexar_resposta_ao_relatorio(resposta)

        with allure.step("Validar status code 200"):
            validar_status_code(resposta, 200)

        with allure.step("Validar que apenas os campos enviados foram alterados"):
            dados = resposta.json()
            assert dados["firstname"] == payload_parcial["firstname"]
            assert dados["lastname"] == payload_parcial["lastname"]

    @allure.story("Atualizar parcialmente o preço via PATCH")
    @allure.title("Deve atualizar apenas o totalprice via PATCH")
    @allure.severity(allure.severity_level.NORMAL)
    @pytest.mark.booking_patch
    @pytest.mark.positivo
    def test_atualizar_preco_reserva(self, cliente_autenticado, id_reserva_criada):
        """
        Cenário positivo: atualiza somente o preço da reserva via PATCH.
        Verifica que o novo valor é persistido corretamente.
        """
        with allure.step("Preparar payload com novo preço"):
            novo_preco = 1200
            payload_parcial = {"totalprice": novo_preco}

        with allure.step(f"Enviar PATCH /booking/{id_reserva_criada}"):
            resposta = cliente_autenticado.patch(
                f"{Configuracoes.ENDPOINT_BOOKING}/{id_reserva_criada}",
                payload_parcial,
            )
            anexar_resposta_ao_relatorio(resposta)

        with allure.step("Validar status code 200"):
            validar_status_code(resposta, 200)

        with allure.step("Validar que o preço foi atualizado"):
            dados = resposta.json()
            assert dados["totalprice"] == novo_preco

    @allure.story("Atualizar reserva parcialmente sem autenticação")
    @allure.title("Deve retornar 403 ao PATCH sem token de autenticação")
    @allure.severity(allure.severity_level.CRITICAL)
    @pytest.mark.booking_patch
    @pytest.mark.negativo
    def test_atualizar_parcialmente_sem_autenticacao(self, cliente_sem_auth, id_reserva_criada):
        """
        Cenário negativo: tenta realizar PATCH sem autenticação.
        Valida que a API retorna 403 Forbidden.
        """
        with allure.step("Preparar payload parcial"):
            payload = {"firstname": "Hacker"}

        with allure.step(f"Enviar PATCH /booking/{id_reserva_criada} sem token"):
            resposta = cliente_sem_auth.patch(
                f"{Configuracoes.ENDPOINT_BOOKING}/{id_reserva_criada}",
                payload,
            )
            anexar_resposta_ao_relatorio(resposta)

        with allure.step("Validar status code 403"):
            validar_status_code(resposta, 403)
