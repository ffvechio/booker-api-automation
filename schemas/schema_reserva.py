"""
============================================================
schemas/schema_reserva.py
Schemas JSON utilizados para validação de contrato das respostas.
Define a estrutura esperada de cada endpoint da API.
============================================================
"""

# Schema do token retornado pelo endpoint de autenticação
SCHEMA_TOKEN_AUTH = {
    "type": "object",
    "required": ["token"],
    "properties": {
        "token": {
            "type": "string",
            "minLength": 1,
            "description": "Token de sessão gerado após autenticação bem-sucedida",
        }
    },
    "additionalProperties": False,
}

# Schema da lista de IDs retornada pelo GET /booking
SCHEMA_LISTA_RESERVAS = {
    "type": "array",
    "items": {
        "type": "object",
        "required": ["bookingid"],
        "properties": {
            "bookingid": {
                "type": "integer",
                "description": "Identificador único da reserva",
            }
        },
    },
}

# Schema completo de uma reserva retornada pelo GET /booking/{id}
SCHEMA_DETALHE_RESERVA = {
    "type": "object",
    "required": [
        "firstname",
        "lastname",
        "totalprice",
        "depositpaid",
        "bookingdates",
    ],
    "properties": {
        "firstname": {
            "type": "string",
            "minLength": 1,
            "description": "Primeiro nome do hóspede",
        },
        "lastname": {
            "type": "string",
            "minLength": 1,
            "description": "Sobrenome do hóspede",
        },
        "totalprice": {
            "type": "integer",
            "minimum": 0,
            "description": "Valor total da reserva em reais",
        },
        "depositpaid": {
            "type": "boolean",
            "description": "Indica se o depósito foi pago",
        },
        "bookingdates": {
            "type": "object",
            "required": ["checkin", "checkout"],
            "properties": {
                "checkin": {
                    "type": "string",
                    "pattern": r"^\d{4}-\d{2}-\d{2}$",
                    "description": "Data de entrada no formato YYYY-MM-DD",
                },
                "checkout": {
                    "type": "string",
                    "pattern": r"^\d{4}-\d{2}-\d{2}$",
                    "description": "Data de saída no formato YYYY-MM-DD",
                },
            },
        },
        "additionalneeds": {
            "type": "string",
            "description": "Necessidades adicionais do hóspede (campo opcional)",
        },
    },
}

# Schema da resposta ao criar uma nova reserva (POST /booking)
SCHEMA_CRIACAO_RESERVA = {
    "type": "object",
    "required": ["bookingid", "booking"],
    "properties": {
        "bookingid": {
            "type": "integer",
            "description": "ID gerado para a nova reserva criada",
        },
        "booking": SCHEMA_DETALHE_RESERVA,
    },
    "additionalProperties": False,
}
