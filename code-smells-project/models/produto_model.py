"""Product data-access model using parameterized SQL queries."""

from __future__ import annotations

import sqlite3
from typing import Any, Optional

from database import get_db
from middlewares.error_handler import ConflictError

PRODUCT_COLUMNS = "id, nome, descricao, preco, estoque, categoria, ativo, criado_em"


class ProdutoModel:
    """Encapsulates all database operations for products."""

    @staticmethod
    def _serialize(row: sqlite3.Row) -> dict[str, Any]:
        return dict(row)

    @classmethod
    def listar_todos(cls) -> list[dict[str, Any]]:
        db = get_db()
        cursor = db.execute(f"SELECT {PRODUCT_COLUMNS} FROM produtos ORDER BY id")
        return [cls._serialize(row) for row in cursor.fetchall()]

    @classmethod
    def buscar_por_id(cls, produto_id: int) -> Optional[dict[str, Any]]:
        db = get_db()
        cursor = db.execute(
            f"SELECT {PRODUCT_COLUMNS} FROM produtos WHERE id = ?",
            (produto_id,),
        )
        row = cursor.fetchone()
        return cls._serialize(row) if row else None

    @classmethod
    def buscar(
        cls,
        termo: str = "",
        categoria: Optional[str] = None,
        preco_min: Optional[float] = None,
        preco_max: Optional[float] = None,
    ) -> list[dict[str, Any]]:
        db = get_db()
        clauses = ["1 = 1"]
        params: list[Any] = []

        if termo:
            like_term = f"%{termo}%"
            clauses.append("(nome LIKE ? OR descricao LIKE ?)")
            params.extend([like_term, like_term])
        if categoria is not None:
            clauses.append("categoria = ?")
            params.append(categoria)
        if preco_min is not None:
            clauses.append("preco >= ?")
            params.append(preco_min)
        if preco_max is not None:
            clauses.append("preco <= ?")
            params.append(preco_max)

        query = f"SELECT {PRODUCT_COLUMNS} FROM produtos WHERE {' AND '.join(clauses)} ORDER BY id"
        cursor = db.execute(query, params)
        return [cls._serialize(row) for row in cursor.fetchall()]

    @staticmethod
    def criar(
        nome: str,
        descricao: str,
        preco: float,
        estoque: int,
        categoria: str,
    ) -> int:
        db = get_db()
        cursor = db.execute(
            """
            INSERT INTO produtos (nome, descricao, preco, estoque, categoria)
            VALUES (?, ?, ?, ?, ?)
            """,
            (nome, descricao, preco, estoque, categoria),
        )
        db.commit()
        return int(cursor.lastrowid)

    @staticmethod
    def atualizar(
        produto_id: int,
        nome: str,
        descricao: str,
        preco: float,
        estoque: int,
        categoria: str,
    ) -> bool:
        db = get_db()
        cursor = db.execute(
            """
            UPDATE produtos
            SET nome = ?, descricao = ?, preco = ?, estoque = ?, categoria = ?
            WHERE id = ?
            """,
            (nome, descricao, preco, estoque, categoria, produto_id),
        )
        db.commit()
        return cursor.rowcount > 0

    @staticmethod
    def deletar(produto_id: int) -> bool:
        db = get_db()
        try:
            cursor = db.execute("DELETE FROM produtos WHERE id = ?", (produto_id,))
            db.commit()
            return cursor.rowcount > 0
        except sqlite3.IntegrityError as exc:
            db.rollback()
            raise ConflictError("Não é possível deletar produto vinculado a pedidos") from exc
