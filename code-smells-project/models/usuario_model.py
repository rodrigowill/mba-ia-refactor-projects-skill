"""User data-access model with safe projections and secure password verification."""

from __future__ import annotations

import sqlite3
from typing import Any, Optional

from config.constants import DEFAULT_USER_ROLE
from database import get_db
from middlewares.error_handler import ConflictError
from utils.security import verify_password

PUBLIC_USER_COLUMNS = "id, nome, email, tipo, criado_em"


class UsuarioModel:
    """Encapsulates all database operations for users without exposing passwords."""

    @staticmethod
    def _serialize_public(row: sqlite3.Row) -> dict[str, Any]:
        return dict(row)

    @classmethod
    def listar_todos(cls) -> list[dict[str, Any]]:
        db = get_db()
        cursor = db.execute(f"SELECT {PUBLIC_USER_COLUMNS} FROM usuarios ORDER BY id")
        return [cls._serialize_public(row) for row in cursor.fetchall()]

    @classmethod
    def buscar_por_id(cls, usuario_id: int) -> Optional[dict[str, Any]]:
        db = get_db()
        cursor = db.execute(
            f"SELECT {PUBLIC_USER_COLUMNS} FROM usuarios WHERE id = ?",
            (usuario_id,),
        )
        row = cursor.fetchone()
        return cls._serialize_public(row) if row else None

    @staticmethod
    def autenticar(email: str, senha_plana: str) -> Optional[dict[str, Any]]:
        db = get_db()
        cursor = db.execute(
            "SELECT id, nome, email, senha, tipo FROM usuarios WHERE email = ?",
            (email,),
        )
        row = cursor.fetchone()
        if not row or not verify_password(row["senha"], senha_plana):
            return None
        return {
            "id": row["id"],
            "nome": row["nome"],
            "email": row["email"],
            "tipo": row["tipo"],
        }

    @staticmethod
    def criar(
        nome: str,
        email: str,
        senha_hash: str,
        tipo: str = DEFAULT_USER_ROLE,
    ) -> int:
        db = get_db()
        try:
            cursor = db.execute(
                """
                INSERT INTO usuarios (nome, email, senha, tipo)
                VALUES (?, ?, ?, ?)
                """,
                (nome, email, senha_hash, tipo),
            )
            db.commit()
            return int(cursor.lastrowid)
        except sqlite3.IntegrityError as exc:
            db.rollback()
            raise ConflictError("Email já cadastrado") from exc
