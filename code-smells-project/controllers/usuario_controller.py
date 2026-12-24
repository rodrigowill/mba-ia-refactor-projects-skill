"""User and authentication controller."""

from __future__ import annotations

import logging

from flask import request

from middlewares.error_handler import NotFoundError, UnauthorizedError
from models.usuario_model import UsuarioModel
from utils.responses import success_response
from utils.security import generate_auth_token, hash_password
from utils.validators import (
    validate_login_payload,
    validate_positive_id,
    validate_usuario_payload,
)

logger = logging.getLogger(__name__)


def listar_usuarios():
    usuarios = UsuarioModel.listar_todos()
    return success_response(dados=usuarios, status_code=200)


def buscar_usuario(usuario_id: int):
    validated_id = validate_positive_id(usuario_id, label="Usuário ID")
    usuario = UsuarioModel.buscar_por_id(validated_id)
    if not usuario:
        raise NotFoundError("Usuário não encontrado")
    return success_response(dados=usuario, status_code=200)


def criar_usuario():
    payload = validate_usuario_payload(request.get_json(silent=True))
    senha_hash = hash_password(payload["senha"])
    usuario_id = UsuarioModel.criar(
        nome=payload["nome"],
        email=payload["email"],
        senha_hash=senha_hash,
    )
    logger.info("Usuário criado com ID %d", usuario_id)
    return success_response(
        dados={"id": usuario_id},
        status_code=201,
        mensagem="Usuário criado",
    )


def login():
    payload = validate_login_payload(request.get_json(silent=True))
    usuario = UsuarioModel.autenticar(payload["email"], payload["senha"])
    if not usuario:
        logger.warning("Tentativa de login inválida para email informado")
        raise UnauthorizedError("Email ou senha inválidos")

    token = generate_auth_token(
        usuario_id=usuario["id"],
        email=usuario["email"],
        tipo=usuario["tipo"],
    )
    logger.info("Login bem-sucedido para usuário ID %d", usuario["id"])
    return success_response(
        dados=usuario,
        status_code=200,
        mensagem="Login OK",
        extra={"token": token},
    )
