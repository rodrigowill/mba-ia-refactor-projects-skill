"""Standardized JSON response builders."""

from __future__ import annotations

from typing import Any, Optional

from flask import Response, jsonify


def success_response(
    dados: Any = None,
    status_code: int = 200,
    mensagem: Optional[str] = None,
    extra: Optional[dict[str, Any]] = None,
) -> tuple[Response, int]:
    """Build a consistent JSON success envelope."""
    payload: dict[str, Any] = {"sucesso": True}
    if dados is not None:
        payload["dados"] = dados
    if mensagem is not None:
        payload["mensagem"] = mensagem
    if extra:
        payload.update(extra)
    return jsonify(payload), status_code


def error_response(message: str, status_code: int) -> tuple[Response, int]:
    """Build a consistent JSON error envelope."""
    return jsonify({"erro": message, "sucesso": False}), status_code
