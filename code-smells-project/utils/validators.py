"""Reusable request payload and query parameter validators."""

from __future__ import annotations

import re
from typing import Any, Optional

from config.constants import (
    DEFAULT_PRODUCT_CATEGORY,
    MAX_PRODUCT_NAME_LENGTH,
    MIN_PASSWORD_LENGTH,
    MIN_PRODUCT_NAME_LENGTH,
    VALID_ORDER_STATUSES,
    VALID_PRODUCT_CATEGORIES,
)
from middlewares.error_handler import ValidationError

EMAIL_PATTERN = re.compile(r"^[^@\s]+@[^@\s]+\.[^@\s]+$")


def _is_number(value: Any) -> bool:
    return isinstance(value, (int, float)) and not isinstance(value, bool)


def _is_int(value: Any) -> bool:
    return isinstance(value, int) and not isinstance(value, bool)


def parse_json_body(raw_payload: Any) -> dict[str, Any]:
    """Validate that the incoming JSON body is a non-empty JSON object."""
    if not isinstance(raw_payload, dict) or not raw_payload:
        raise ValidationError("Dados inválidos")
    return raw_payload


def validate_positive_id(value: Any, label: str = "ID") -> int:
    """Validate that an identifier is a positive integer."""
    if not _is_int(value) or value <= 0:
        raise ValidationError(f"{label} inválido")
    return value


def validate_produto_payload(raw_payload: Any) -> dict[str, Any]:
    """Validate product creation and update payloads consistently."""
    payload = parse_json_body(raw_payload)

    if "nome" not in payload:
        raise ValidationError("Nome é obrigatório")
    if "preco" not in payload:
        raise ValidationError("Preço é obrigatório")
    if "estoque" not in payload:
        raise ValidationError("Estoque é obrigatório")

    nome = payload["nome"]
    descricao = payload.get("descricao", "")
    preco = payload["preco"]
    estoque = payload["estoque"]
    categoria = payload.get("categoria", DEFAULT_PRODUCT_CATEGORY)

    if not isinstance(nome, str):
        raise ValidationError("Nome deve ser uma string")
    nome = nome.strip()
    if len(nome) < MIN_PRODUCT_NAME_LENGTH:
        raise ValidationError("Nome muito curto")
    if len(nome) > MAX_PRODUCT_NAME_LENGTH:
        raise ValidationError("Nome muito longo")

    if not isinstance(descricao, str):
        raise ValidationError("Descrição deve ser uma string")

    if not _is_number(preco):
        raise ValidationError("Preço deve ser um número")
    if preco < 0:
        raise ValidationError("Preço não pode ser negativo")

    if not _is_int(estoque):
        raise ValidationError("Estoque deve ser um número inteiro")
    if estoque < 0:
        raise ValidationError("Estoque não pode ser negativo")

    if not isinstance(categoria, str) or categoria not in VALID_PRODUCT_CATEGORIES:
        valid_list = ", ".join(VALID_PRODUCT_CATEGORIES)
        raise ValidationError(f"Categoria inválida. Válidas: {valid_list}")

    return {
        "nome": nome,
        "descricao": descricao,
        "preco": float(preco),
        "estoque": estoque,
        "categoria": categoria,
    }


def validate_product_search_params(
    termo: str,
    categoria: Optional[str],
    preco_min_raw: Optional[str],
    preco_max_raw: Optional[str],
) -> dict[str, Any]:
    """Validate query parameters for product search."""
    preco_min: Optional[float] = None
    preco_max: Optional[float] = None

    if preco_min_raw is not None and preco_min_raw != "":
        try:
            preco_min = float(preco_min_raw)
        except ValueError as exc:
            raise ValidationError("preco_min deve ser numérico") from exc
        if preco_min < 0:
            raise ValidationError("preco_min não pode ser negativo")

    if preco_max_raw is not None and preco_max_raw != "":
        try:
            preco_max = float(preco_max_raw)
        except ValueError as exc:
            raise ValidationError("preco_max deve ser numérico") from exc
        if preco_max < 0:
            raise ValidationError("preco_max não pode ser negativo")

    if preco_min is not None and preco_max is not None and preco_min > preco_max:
        raise ValidationError("preco_min não pode ser maior que preco_max")

    return {
        "termo": termo.strip(),
        "categoria": categoria.strip() if categoria else None,
        "preco_min": preco_min,
        "preco_max": preco_max,
    }


def validate_usuario_payload(raw_payload: Any) -> dict[str, str]:
    """Validate user registration payload."""
    payload = parse_json_body(raw_payload)

    nome = payload.get("nome", "")
    email = payload.get("email", "")
    senha = payload.get("senha", "")

    if not isinstance(nome, str) or not isinstance(email, str) or not isinstance(senha, str):
        raise ValidationError("Nome, email e senha devem ser strings")

    nome = nome.strip()
    email = email.strip().lower()

    if not nome or not email or not senha:
        raise ValidationError("Nome, email e senha são obrigatórios")

    if not EMAIL_PATTERN.match(email):
        raise ValidationError("Email inválido")

    if len(senha) < MIN_PASSWORD_LENGTH:
        raise ValidationError(f"Senha deve ter pelo menos {MIN_PASSWORD_LENGTH} caracteres")

    return {"nome": nome, "email": email, "senha": senha}


def validate_login_payload(raw_payload: Any) -> dict[str, str]:
    """Validate login credentials payload."""
    payload = parse_json_body(raw_payload)

    email = payload.get("email", "")
    senha = payload.get("senha", "")

    if not isinstance(email, str) or not isinstance(senha, str):
        raise ValidationError("Email e senha devem ser strings")

    email = email.strip().lower()
    if not email or not senha:
        raise ValidationError("Email e senha são obrigatórios")

    return {"email": email, "senha": senha}


def validate_pedido_payload(raw_payload: Any) -> dict[str, Any]:
    """Validate order creation payload and its item list."""
    payload = parse_json_body(raw_payload)

    usuario_id = payload.get("usuario_id")
    if usuario_id is None:
        raise ValidationError("Usuario ID é obrigatório")
    usuario_id = validate_positive_id(usuario_id, label="Usuario ID")

    itens = payload.get("itens")
    if not isinstance(itens, list) or not itens:
        raise ValidationError("Pedido deve ter pelo menos 1 item")

    validated_items: list[dict[str, int]] = []
    for item in itens:
        if not isinstance(item, dict):
            raise ValidationError("Cada item do pedido deve ser um objeto")
        produto_id = validate_positive_id(item.get("produto_id"), label="produto_id")
        quantidade = validate_positive_id(item.get("quantidade"), label="quantidade")
        validated_items.append({"produto_id": produto_id, "quantidade": quantidade})

    return {"usuario_id": usuario_id, "itens": validated_items}


def validate_order_status_payload(raw_payload: Any) -> str:
    """Validate order status update payload."""
    payload = parse_json_body(raw_payload)
    novo_status = payload.get("status", "")
    if not isinstance(novo_status, str) or novo_status not in VALID_ORDER_STATUSES:
        raise ValidationError("Status inválido")
    return novo_status
