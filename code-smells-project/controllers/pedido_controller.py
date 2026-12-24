"""Order controller orchestrating creation, listing, and status updates."""

from __future__ import annotations

import logging

from flask import request

from config.constants import ORDER_STATUS_APPROVED, ORDER_STATUS_CANCELED
from models.pedido_model import PedidoModel
from utils.responses import success_response
from utils.validators import (
    validate_order_status_payload,
    validate_pedido_payload,
    validate_positive_id,
)

logger = logging.getLogger(__name__)


def criar_pedido():
    payload = validate_pedido_payload(request.get_json(silent=True))
    resultado = PedidoModel.criar(
        usuario_id=payload["usuario_id"],
        itens=payload["itens"],
    )
    logger.info(
        "Pedido %d criado para usuário %d (total=%.2f)",
        resultado["pedido_id"],
        payload["usuario_id"],
        resultado["total"],
    )
    return success_response(
        dados=resultado,
        status_code=201,
        mensagem="Pedido criado com sucesso",
    )


def listar_todos_pedidos():
    pedidos = PedidoModel.listar()
    return success_response(dados=pedidos, status_code=200)


def listar_pedidos_usuario(usuario_id: int):
    validated_id = validate_positive_id(usuario_id, label="Usuário ID")
    pedidos = PedidoModel.listar(usuario_id=validated_id)
    return success_response(dados=pedidos, status_code=200)


def atualizar_status_pedido(pedido_id: int):
    validated_id = validate_positive_id(pedido_id, label="Pedido ID")
    novo_status = validate_order_status_payload(request.get_json(silent=True))

    previous_status = PedidoModel.atualizar_status(validated_id, novo_status)

    if novo_status == ORDER_STATUS_APPROVED:
        logger.info("Pedido %d aprovado; pronto para envio", validated_id)
    elif novo_status == ORDER_STATUS_CANCELED and previous_status != ORDER_STATUS_CANCELED:
        logger.info("Pedido %d cancelado; estoque restaurado", validated_id)

    return success_response(status_code=200, mensagem="Status atualizado")
