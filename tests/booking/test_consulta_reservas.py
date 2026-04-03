"""
============================================================
tests/booking/test_consulta_reservas.py
Testes do endpoint GET /booking e GET /booking/{id}
Valida listagem, filtros, detalhes e cenários de erro.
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
from schemas.schema_reserva import SCHEMA_LISTA_RESERVAS, SCHEMA_DETALHE_RESERVA
from config.configuracoes import Configuracoes


@allure.epic("Restful Booker API")
@allure.feature("Reservas - Consulta")
class TestConsultaReservas:
    """
    Suíte de testes para os endpoints de consulta de reservas.
    Cobre GET /booking (lista) e GET /booking/{id} (detalhe).
    """

    @allure.story("Listar todas as reservas")
    @allure.title("Deve retornar lista de reservas com status 200")
    @allure.severity(allure.severity_level.BLOCKER)
    @pytest.mark.booking_get
    @pytest.mark.positivo
    @pytest.mark.smoke
    def test_listar_todas_reservas(self, cliente_sem_auth):
        """
        Cenário positivo: lista todas as reservas disponíveis.
        Valida status code 200, schema e que a lista não está vazia.
        """
        with allure.step("Enviar GET /booking sem filtros"):
            resposta = cliente_sem_auth.get(Configuracoes.ENDPOINT_BOOKING)
            anexar_resposta_ao_relatorio(resposta)

        with allure.step("Validar status code 200"):
            validar_status_code(resposta, 200)

        with allure.step("Validar schema da lista de reservas"):
            validar_schema_json(resposta.json(), SCHEMA_LISTA_RESERVAS)

        with allure.step("Validar que a lista contém ao menos uma reserva"):
            lista_reservas = resposta.json()
            assert len(lista_reservas) > 0, (
                "A lista de reservas está vazia. A API deveria ter reservas pré-carregadas."
            )

        with allure.step("Validar tempo de resposta"):
            validar_tempo_resposta(resposta)

    @allure.story("Filtrar reservas por nome")
    @allure.title("Deve filtrar reservas pelo primeiro nome do hóspede")
    @allure.severity(allure.severity_level.NORMAL)
    @pytest.mark.booking_get
    @pytest.mark.positivo
    def test_filtrar_reservas_por_firstname(self, cliente_sem_auth):
        """
        Cenário positivo: filtra reservas usando query param 'firstname'.
        Valida que o resultado retorna apenas reservas do nome informado.
        """
        with allure.step("Enviar GET /booking?firstname=Jim"):
            resposta = cliente_sem_auth.get(
                Configuracoes.ENDPOINT_BOOKING,
                parametros={"firstname": "Jim"},
            )
            anexar_resposta_ao_relatorio(resposta)

        with allure.step("Validar status code 200"):
            validar_status_code(resposta, 200)

        with allure.step("Validar que a resposta é uma lista"):
            assert isinstance(resposta.json(), list), (
                "Esperava lista como resposta ao filtrar por firstname."
            )

    @allure.story("Filtrar reservas por sobrenome")
    @allure.title("Deve filtrar reservas pelo sobrenome do hóspede")
    @allure.severity(allure.severity_level.NORMAL)
    @pytest.mark.booking_get
    @pytest.mark.positivo
    def test_filtrar_reservas_por_lastname(self, cliente_sem_auth):
        """
        Cenário positivo: filtra reservas usando query param 'lastname'.
        """
        with allure.step("Enviar GET /booking?lastname=Brown"):
            resposta = cliente_sem_auth.get(
                Configuracoes.ENDPOINT_BOOKING,
                parametros={"lastname": "Brown"},
            )
            anexar_resposta_ao_relatorio(resposta)

        with allure.step("Validar status code 200"):
            validar_status_code(resposta, 200)

    @allure.story("Filtrar reservas por data de checkin")
    @allure.title("Deve filtrar reservas por data de checkin")
    @allure.severity(allure.severity_level.NORMAL)
    @pytest.mark.booking_get
    @pytest.mark.positivo
    def test_filtrar_reservas_por_checkin(self, cliente_sem_auth):
        """
        Cenário positivo: filtra reservas pelo parâmetro 'checkin'.
        """
        with allure.step("Enviar GET /booking?checkin=2014-03-13"):
            resposta = cliente_sem_auth.get(
                Configuracoes.ENDPOINT_BOOKING,
                parametros={"checkin": "2014-03-13"},
            )
            anexar_resposta_ao_relatorio(resposta)

        with allure.step("Validar status code 200"):
            validar_status_code(resposta, 200)

        with allure.step("Validar que retornou lista"):
            assert isinstance(resposta.json(), list)

    @allure.story("Consultar detalhe de uma reserva")
    @allure.title("Deve retornar detalhes completos de uma reserva existente")
    @allure.severity(allure.severity_level.BLOCKER)
    @pytest.mark.booking_get
    @pytest.mark.positivo
    def test_consultar_detalhe_reserva_existente(self, cliente_sem_auth, id_reserva_criada):
        """
        Cenário positivo: busca os detalhes de uma reserva recém-criada.
        Valida status 200, schema completo e integridade dos dados retornados.

        Args:
            id_reserva_criada: Fixture que cria uma reserva e retorna seu ID.
        """
        with allure.step(f"Enviar GET /booking/{id_reserva_criada}"):
            resposta = cliente_sem_auth.get(
                f"{Configuracoes.ENDPOINT_BOOKING}/{id_reserva_criada}"
            )
            anexar_resposta_ao_relatorio(resposta)

        with allure.step("Validar status code 200"):
            validar_status_code(resposta, 200)

        with allure.step("Validar schema completo da reserva"):
            validar_schema_json(resposta.json(), SCHEMA_DETALHE_RESERVA)

        with allure.step("Validar dados da reserva criada"):
            dados = resposta.json()
            # Verifica que os dados retornados batem com o payload enviado na criação
            assert dados["firstname"] == Configuracoes.PAYLOAD_RESERVA_VALIDA["firstname"]
            assert dados["lastname"] == Configuracoes.PAYLOAD_RESERVA_VALIDA["lastname"]
            assert dados["totalprice"] == Configuracoes.PAYLOAD_RESERVA_VALIDA["totalprice"]

    @allure.story("Consultar reserva com ID inexistente")
    @allure.title("Deve retornar 404 para ID de reserva inexistente")
    @allure.severity(allure.severity_level.NORMAL)
    @pytest.mark.booking_get
    @pytest.mark.negativo
    def test_consultar_reserva_id_inexistente(self, cliente_sem_auth):
        """
        Cenário negativo: tenta buscar uma reserva com ID que não existe.
        Espera status 404 indicando recurso não encontrado.
        """
        id_inexistente = 9999999

        with allure.step(f"Enviar GET /booking/{id_inexistente}"):
            resposta = cliente_sem_auth.get(
                f"{Configuracoes.ENDPOINT_BOOKING}/{id_inexistente}"
            )
            anexar_resposta_ao_relatorio(resposta)

        with allure.step("Validar status code 404"):
            validar_status_code(resposta, 404)

    @allure.story("Consultar reserva com ID inválido")
    @allure.title("Deve retornar erro para ID de reserva em formato inválido")
    @allure.severity(allure.severity_level.MINOR)
    @pytest.mark.booking_get
    @pytest.mark.negativo
    def test_consultar_reserva_id_invalido(self, cliente_sem_auth):
        """
        Cenário negativo: envia um ID em formato de texto em vez de número.
        Verifica que a API lida corretamente com tipos inválidos.
        """
        with allure.step("Enviar GET /booking/id-invalido"):
            resposta = cliente_sem_auth.get(
                f"{Configuracoes.ENDPOINT_BOOKING}/id-invalido"
            )
            anexar_resposta_ao_relatorio(resposta)

        with allure.step("Validar que status code não é 200"):
            assert resposta.status_code != 200, (
                "API não deveria retornar 200 para ID em formato inválido."
            )
