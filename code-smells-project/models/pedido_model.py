"""Order data-access model using batch queries, JOINs, and atomic transactions."""

from __future__ import annotations

from collections import defaultdict
from typing import Any, Optional

from config.constants import (
    ORDER_STATUS_CANCELED,
    ORDER_STATUS_PENDING,
    UNKNOWN_PRODUCT_NAME,
)
from database import get_db
from middlewares.error_handler import NotFoundError, ValidationError


class PedidoModel:
    """Encapsulates all database operations for orders and order items."""

    @staticmethod
    def criar(usuario_id: int, itens: list[dict[str, int]]) -> dict[str, Any]:
        db = get_db()
        user_row = db.execute(
            "SELECT id FROM usuarios WHERE id = ?",
            (usuario_id,),
        ).fetchone()
        if not user_row:
            raise NotFoundError("Usuário não encontrado")

        requested_quantities: dict[int, int] = defaultdict(int)
        for item in itens:
            requested_quantities[item["produto_id"]] += item["quantidade"]

        product_ids = list(requested_quantities.keys())
        placeholders = ", ".join("?" for _ in product_ids)
        product_rows = db.execute(
            f"SELECT id, nome, preco, estoque FROM produtos WHERE id IN ({placeholders})",
            product_ids,
        ).fetchall()
        products_by_id = {row["id"]: row for row in product_rows}

        for produto_id, total_quantity in requested_quantities.items():
            produto = products_by_id.get(produto_id)
            if produto is None:
                raise ValidationError(f"Produto {produto_id} não encontrado")
            if produto["estoque"] < total_quantity:
                raise ValidationError(f"Estoque insuficiente para {produto['nome']}")

        total = 0.0
        for item in itens:
            produto = products_by_id[item["produto_id"]]
            total += float(produto["preco"]) * item["quantidade"]
        total = round(total, 2)

        try:
            cursor = db.execute(
                "INSERT INTO pedidos (usuario_id, status, total) VALUES (?, ?, ?)",
                (usuario_id, ORDER_STATUS_PENDING, total),
            )
            pedido_id = int(cursor.lastrowid)

            item_rows = [
                (
                    pedido_id,
                    item["produto_id"],
                    item["quantidade"],
                    float(products_by_id[item["produto_id"]]["preco"]),
                )
                for item in itens
            ]
            db.executemany(
                """
                INSERT INTO itens_pedido (pedido_id, produto_id, quantidade, preco_unitario)
                VALUES (?, ?, ?, ?)
                """,
                item_rows,
            )

            stock_updates = [
                (quantity, produto_id)
                for produto_id, quantity in requested_quantities.items()
            ]
            db.executemany(
                "UPDATE produtos SET estoque = estoque - ? WHERE id = ?",
                stock_updates,
            )
            db.commit()
        except Exception:
            db.rollback()
            raise

        return {"pedido_id": pedido_id, "total": total}

    @staticmethod
    def listar(usuario_id: Optional[int] = None) -> list[dict[str, Any]]:
        db = get_db()
        base_query = """
            SELECT
                p.id,
                p.usuario_id,
                p.status,
                p.total,
                p.criado_em,
                ip.produto_id,
                ip.quantidade,
                ip.preco_unitario,
                pr.nome AS produto_nome
            FROM pedidos p
            LEFT JOIN itens_pedido ip ON ip.pedido_id = p.id
            LEFT JOIN produtos pr ON pr.id = ip.produto_id
        """
        params: list[Any] = []
        if usuario_id is not None:
            base_query += " WHERE p.usuario_id = ?"
            params.append(usuario_id)
        base_query += " ORDER BY p.id, ip.id"

        rows = db.execute(base_query, params).fetchall()
        orders_by_id: dict[int, dict[str, Any]] = {}

        for row in rows:
            pedido_id = row["id"]
            if pedido_id not in orders_by_id:
                orders_by_id[pedido_id] = {
                    "id": pedido_id,
                    "usuario_id": row["usuario_id"],
                    "status": row["status"],
                    "total": row["total"],
                    "criado_em": row["criado_em"],
                    "itens": [],
                }
            if row["produto_id"] is not None:
                orders_by_id[pedido_id]["itens"].append(
                    {
                        "produto_id": row["produto_id"],
                        "produto_nome": row["produto_nome"] or UNKNOWN_PRODUCT_NAME,
                        "quantidade": row["quantidade"],
                        "preco_unitario": row["preco_unitario"],
                    }
                )

        return list(orders_by_id.values())

    @staticmethod
    def atualizar_status(pedido_id: int, novo_status: str) -> str:
        db = get_db()
        existing = db.execute(
            "SELECT id, status FROM pedidos WHERE id = ?",
            (pedido_id,),
        ).fetchone()
        if not existing:
            raise NotFoundError("Pedido não encontrado")

        previous_status = existing["status"]
        try:
            db.execute(
                "UPDATE pedidos SET status = ? WHERE id = ?",
                (novo_status, pedido_id),
            )
            if (
                novo_status == ORDER_STATUS_CANCELED
                and previous_status != ORDER_STATUS_CANCELED
            ):
                item_rows = db.execute(
                    "SELECT produto_id, quantidade FROM itens_pedido WHERE pedido_id = ?",
                    (pedido_id,),
                ).fetchall()
                stock_restores = [
                    (row["quantidade"], row["produto_id"]) for row in item_rows
                ]
                if stock_restores:
                    db.executemany(
                        "UPDATE produtos SET estoque = estoque + ? WHERE id = ?",
                        stock_restores,
                    )
            db.commit()
        except Exception:
            db.rollback()
            raise

        return previous_status
