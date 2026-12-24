"""Health-check and API metadata controller."""

from __future__ import annotations

from flask import jsonify

from config.constants import API_VERSION
from models.health_model import HealthModel


def index():
    return (
        jsonify(
            {
                "mensagem": "Bem-vindo à API da Loja",
                "versao": API_VERSION,
                "endpoints": {
                    "produtos": "/produtos",
                    "usuarios": "/usuarios",
                    "pedidos": "/pedidos",
                    "login": "/login",
                    "relatorios": "/relatorios/vendas",
                    "health": "/health",
                },
            }
        ),
        200,
    )


def health_check():
    counts = HealthModel.obter_contagens()
    return (
        jsonify(
            {
                "status": "ok",
                "database": "connected",
                "counts": counts,
                "versao": API_VERSION,
            }
        ),
        200,
    )
