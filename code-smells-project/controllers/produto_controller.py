"""Product controller handling validation and response orchestration."""

from __future__ import annotations

import logging

from flask import request

from middlewares.error_handler import NotFoundError
from models.produto_model import ProdutoModel
from utils.responses import success_response
from utils.validators import (
    validate_positive_id,
    validate_product_search_params,
    validate_produto_payload,
)

logger = logging.getLogger(__name__)


def listar_produtos():
    produtos = ProdutoModel.listar_todos()
    logger.info("Listando %d produtos", len(produtos))
    return success_response(dados=produtos, status_code=200)


def buscar_produto(produto_id: int):
    validated_id = validate_positive_id(produto_id, label="Produto ID")
    produto = ProdutoModel.buscar_por_id(validated_id)
    if not produto:
        raise NotFoundError("Produto não encontrado")
    return success_response(dados=produto, status_code=200)


def buscar_produtos():
    params = validate_product_search_params(
        termo=request.args.get("q", ""),
        categoria=request.args.get("categoria"),
        preco_min_raw=request.args.get("preco_min"),
        preco_max_raw=request.args.get("preco_max"),
    )
    resultados = ProdutoModel.buscar(**params)
    return success_response(
        dados=resultados,
        status_code=200,
        extra={"total": len(resultados)},
    )


def criar_produto():
    payload = validate_produto_payload(request.get_json(silent=True))
    produto_id = ProdutoModel.criar(**payload)
    logger.info("Produto criado com ID %d", produto_id)
    return success_response(
        dados={"id": produto_id},
        status_code=201,
        mensagem="Produto criado",
    )


def atualizar_produto(produto_id: int):
    validated_id = validate_positive_id(produto_id, label="Produto ID")
    produto_existente = ProdutoModel.buscar_por_id(validated_id)
    if not produto_existente:
        raise NotFoundError("Produto não encontrado")

    payload = validate_produto_payload(request.get_json(silent=True))
    ProdutoModel.atualizar(produto_id=validated_id, **payload)
    logger.info("Produto %d atualizado", validated_id)
    return success_response(status_code=200, mensagem="Produto atualizado")


def deletar_produto(produto_id: int):
    validated_id = validate_positive_id(produto_id, label="Produto ID")
    produto_existente = ProdutoModel.buscar_por_id(validated_id)
    if not produto_existente:
        raise NotFoundError("Produto não encontrado")

    ProdutoModel.deletar(validated_id)
    logger.info("Produto %d deletado", validated_id)
    return success_response(status_code=200, mensagem="Produto deletado")
