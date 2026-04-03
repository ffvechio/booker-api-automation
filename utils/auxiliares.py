"""
============================================================
utils/auxiliares.py
Funções auxiliares reutilizáveis nos testes.
Centraliza validações comuns para evitar duplicação de código.
============================================================
"""

import jsonschema
import allure


def validar_status_code(resposta, codigo_esperado: int) -> None:
    """
    Valida se o status code da resposta corresponde ao esperado.
    Exibe mensagem descritiva em caso de falha.

    Args:
        resposta: Objeto Response da requisição HTTP.
        codigo_esperado: Código HTTP esperado (ex: 200, 201, 403).
    """
    mensagem_erro = (
        f"Status code incorreto.\n"
        f"Esperado: {codigo_esperado}\n"
        f"Recebido: {resposta.status_code}\n"
        f"Body: {resposta.text}"
    )
    assert resposta.status_code == codigo_esperado, mensagem_erro


def validar_schema_json(dados_resposta: dict, schema: dict) -> None:
    """
    Valida se o body da resposta está em conformidade com o schema JSON.
    Utiliza a biblioteca jsonschema para verificação de contrato.

    Args:
        dados_resposta: Dicionário com o body da resposta (response.json()).
        schema: Dicionário contendo o schema JSON esperado.

    Raises:
        AssertionError: Se o body não corresponder ao schema definido.
    """
    try:
        jsonschema.validate(instance=dados_resposta, schema=schema)
    except jsonschema.ValidationError as erro:
        raise AssertionError(
            f"Falha na validação de contrato (schema):\n{erro.message}"
        )


def validar_campo_presente(dados: dict, campo: str) -> None:
    """
    Verifica se um campo obrigatório está presente no body da resposta.

    Args:
        dados: Dicionário com os dados da resposta.
        campo: Nome do campo esperado no dicionário.
    """
    assert campo in dados, (
        f"Campo obrigatório '{campo}' ausente na resposta.\n"
        f"Campos presentes: {list(dados.keys())}"
    )


def validar_tempo_resposta(resposta, tempo_maximo_segundos: float = 5.0) -> None:
    """
    Verifica se o tempo de resposta está dentro do limite aceitável.
    Útil para identificar degradações de performance.

    Args:
        resposta: Objeto Response da requisição HTTP.
        tempo_maximo_segundos: Limite máximo aceitável em segundos (padrão: 5s).
    """
    tempo_real = resposta.elapsed.total_seconds()
    assert tempo_real <= tempo_maximo_segundos, (
        f"Tempo de resposta excedeu o limite.\n"
        f"Limite: {tempo_maximo_segundos}s | Tempo real: {tempo_real:.2f}s"
    )


def anexar_resposta_ao_relatorio(resposta) -> None:
    """
    Anexa os detalhes completos da resposta HTTP ao relatório Allure.
    Melhora a rastreabilidade e facilita o diagnóstico de falhas.

    Args:
        resposta: Objeto Response da requisição HTTP.
    """
    allure.attach(
        body=str(resposta.status_code),
        name="Status Code",
        attachment_type=allure.attachment_type.TEXT,
    )
    allure.attach(
        body=resposta.text,
        name="Body da Resposta",
        attachment_type=allure.attachment_type.JSON,
    )
    allure.attach(
        body=str(dict(resposta.headers)),
        name="Headers da Resposta",
        attachment_type=allure.attachment_type.TEXT,
    )
