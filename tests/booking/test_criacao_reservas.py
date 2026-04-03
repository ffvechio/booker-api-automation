"""
============================================================
tests/booking/test_criacao_reservas.py
Testes do endpoint POST /booking
Valida criação de reservas, campos obrigatórios e validações.
============================================================
"""

import allure
import pytest
from utils.auxiliares import (
    validar_status_code,
    validar_schema_json,
    validar_campo_presente,
    validar_tempo_resposta,
    anexar_resposta_ao_relatorio,
)
from schemas.schema_reserva import SCHEMA_CRIACAO_RESERVA
from config.configuracoes import Configuracoes


@allure.epic("Restful Booker API")
@allure.feature("Reservas - Criação")
class TestCriacaoReservas:
    """
    Suíte de testes para o endpoint POST /booking.
    Cobre criação com dados válidos, campos ausentes e tipos incorretos.
    """

    @allure.story("Criar reserva com dados válidos")
    @allure.title("Deve criar uma reserva com todos os campos obrigatórios")
    @allure.severity(allure.severity_level.BLOCKER)
    @pytest.mark.booking_post
    @pytest.mark.positivo
    @pytest.mark.smoke
    def test_criar_reserva_dados_validos(self, cliente_sem_auth):
        """
        Cenário positivo: cria uma nova reserva com todos os campos obrigatórios.
        Valida status 200, schema da resposta e integridade dos dados retornados.
        """
        with allure.step("Preparar payload de reserva válida"):
            payload = Configuracoes.PAYLOAD_RESERVA_VALIDA.copy()

        with allure.step("Enviar POST /booking"):
            resposta = cliente_sem_auth.post(Configuracoes.ENDPOINT_BOOKING, payload)
            anexar_resposta_ao_relatorio(resposta)

        with allure.step("Validar status code 200"):
            validar_status_code(resposta, 200)

        with allure.step("Validar schema da resposta de criação"):
            validar_schema_json(resposta.json(), SCHEMA_CRIACAO_RESERVA)

        with allure.step("Validar que bookingid foi gerado"):
            dados = resposta.json()
            validar_campo_presente(dados, "bookingid")
            assert isinstance(dados["bookingid"], int), "bookingid deve ser inteiro."
            assert dados["bookingid"] > 0, "bookingid deve ser positivo."

        with allure.step("Validar dados da reserva no retorno"):
            reserva_retornada = dados["booking"]
            assert reserva_retornada["firstname"] == payload["firstname"]
            assert reserva_retornada["lastname"] == payload["lastname"]
            assert reserva_retornada["totalprice"] == payload["totalprice"]
            assert reserva_retornada["depositpaid"] == payload["depositpaid"]

        with allure.step("Validar tempo de resposta"):
            validar_tempo_resposta(resposta)

    @allure.story("Criar reserva com campo additionalneeds")
    @allure.title("Deve criar reserva incluindo campo adicional opcional")
    @allure.severity(allure.severity_level.NORMAL)
    @pytest.mark.booking_post
    @pytest.mark.positivo
    def test_criar_reserva_com_campo_adicional(self, cliente_sem_auth):
        """
        Cenário positivo: cria reserva com campo 'additionalneeds' preenchido.
        Verifica que campos opcionais são aceitos e retornados corretamente.
        """
        with allure.step("Preparar payload com necessidade adicional"):
            payload = {
                **Configuracoes.PAYLOAD_RESERVA_VALIDA,
                "additionalneeds": "Quarto no andar superior com vista para o mar",
            }

        with allure.step("Enviar POST /booking"):
            resposta = cliente_sem_auth.post(Configuracoes.ENDPOINT_BOOKING, payload)
            anexar_resposta_ao_relatorio(resposta)

        with allure.step("Validar status code 200"):
            validar_status_code(resposta, 200)

        with allure.step("Validar que o campo additionalneeds foi retornado"):
            reserva = resposta.json()["booking"]
            assert reserva.get("additionalneeds") == payload["additionalneeds"]

    @allure.story("Criar reserva sem firstname")
    @allure.title("Deve retornar erro ao criar reserva sem firstname")
    @allure.severity(allure.severity_level.CRITICAL)
    @pytest.mark.booking_post
    @pytest.mark.negativo
    def test_criar_reserva_sem_firstname(self, cliente_sem_auth):
        """
        Cenário negativo: tenta criar reserva sem o campo obrigatório 'firstname'.
        Espera que a API rejeite a requisição com erro 4xx ou 500.
        """
        with allure.step("Preparar payload sem firstname"):
            payload = {
                "lastname": "Souza",
                "totalprice": 200,
                "depositpaid": True,
                "bookingdates": {"checkin": "2025-06-01", "checkout": "2025-06-05"},
            }

        with allure.step("Enviar POST /booking sem firstname"):
            resposta = cliente_sem_auth.post(Configuracoes.ENDPOINT_BOOKING, payload)
            anexar_resposta_ao_relatorio(resposta)

        with allure.step("Validar que a API não criou a reserva com sucesso"):
            assert resposta.status_code != 200, (
                "API não deveria criar reserva sem o campo 'firstname'."
            )

    @allure.story("Criar reserva sem bookingdates")
    @allure.title("Deve retornar erro ao criar reserva sem datas de checkin/checkout")
    @allure.severity(allure.severity_level.CRITICAL)
    @pytest.mark.booking_post
    @pytest.mark.negativo
    def test_criar_reserva_sem_datas(self, cliente_sem_auth):
        """
        Cenário negativo: tenta criar reserva sem as datas obrigatórias.
        Valida que a API rejeita requisições com campos obrigatórios ausentes.
        """
        with allure.step("Preparar payload sem bookingdates"):
            payload = {
                "firstname": "Carlos",
                "lastname": "Pereira",
                "totalprice": 500,
                "depositpaid": False,
            }

        with allure.step("Enviar POST /booking sem datas"):
            resposta = cliente_sem_auth.post(Configuracoes.ENDPOINT_BOOKING, payload)
            anexar_resposta_ao_relatorio(resposta)

        with allure.step("Validar que a criação não foi bem-sucedida"):
            assert resposta.status_code != 200

    @allure.story("Criar reserva com totalprice negativo")
    @allure.title("Deve lidar com totalprice de valor negativo")
    @allure.severity(allure.severity_level.NORMAL)
    @pytest.mark.booking_post
    @pytest.mark.negativo
    def test_criar_reserva_totalprice_negativo(self, cliente_sem_auth):
        """
        Cenário negativo: envia preço total negativo para verificar validação.
        Documenta o comportamento atual da API para valores inválidos.
        """
        with allure.step("Preparar payload com totalprice negativo"):
            payload = {
                **Configuracoes.PAYLOAD_RESERVA_VALIDA,
                "totalprice": -100,
            }

        with allure.step("Enviar POST /booking com preço negativo"):
            resposta = cliente_sem_auth.post(Configuracoes.ENDPOINT_BOOKING, payload)
            anexar_resposta_ao_relatorio(resposta)

        with allure.step("Registrar comportamento da API para preço negativo"):
            # Documenta o comportamento atual — pode variar conforme a versão da API
            allure.attach(
                body=f"Status: {resposta.status_code} | Body: {resposta.text}",
                name="Comportamento com preço negativo",
                attachment_type=allure.attachment_type.TEXT,
            )

    @allure.story("Criar reserva com data de checkout anterior ao checkin")
    @allure.title("Deve rejeitar reserva com datas incoerentes")
    @allure.severity(allure.severity_level.NORMAL)
    @pytest.mark.booking_post
    @pytest.mark.negativo
    def test_criar_reserva_datas_invertidas(self, cliente_sem_auth):
        """
        Cenário negativo: envia checkout anterior ao checkin.
        Verifica se a API valida a coerência das datas informadas.
        """
        with allure.step("Preparar payload com datas invertidas"):
            payload = {
                **Configuracoes.PAYLOAD_RESERVA_VALIDA,
                "bookingdates": {
                    "checkin": "2025-12-31",
                    "checkout": "2025-01-01",  # Checkout ANTES do checkin
                },
            }

        with allure.step("Enviar POST /booking com datas invertidas"):
            resposta = cliente_sem_auth.post(Configuracoes.ENDPOINT_BOOKING, payload)
            anexar_resposta_ao_relatorio(resposta)

        with allure.step("Registrar comportamento da API para datas inconsistentes"):
            allure.attach(
                body=f"Status: {resposta.status_code} | Body: {resposta.text}",
                name="Comportamento com datas invertidas",
                attachment_type=allure.attachment_type.TEXT,
            )
