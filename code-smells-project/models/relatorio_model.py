"""Sales report data-access model using a single aggregated SQL query."""

from __future__ import annotations

from typing import Any

from config.constants import (
    ORDER_STATUS_APPROVED,
    ORDER_STATUS_CANCELED,
    ORDER_STATUS_PENDING,
)
from database import get_db


class RelatorioModel:
    """Encapsulates aggregated reporting queries."""

    @staticmethod
    def obter_metricas_vendas() -> dict[str, Any]:
        db = get_db()
        row = db.execute(
            """
            SELECT
                COUNT(*) AS total_pedidos,
                COALESCE(SUM(total), 0.0) AS faturamento,
                COALESCE(SUM(CASE WHEN status = ? THEN 1 ELSE 0 END), 0) AS pedidos_pendentes,
                COALESCE(SUM(CASE WHEN status = ? THEN 1 ELSE 0 END), 0) AS pedidos_aprovados,
                COALESCE(SUM(CASE WHEN status = ? THEN 1 ELSE 0 END), 0) AS pedidos_cancelados
            FROM pedidos
            """,
            (ORDER_STATUS_PENDING, ORDER_STATUS_APPROVED, ORDER_STATUS_CANCELED),
        ).fetchone()
        return {
            "total_pedidos": int(row["total_pedidos"]),
            "faturamento": float(row["faturamento"]),
            "pedidos_pendentes": int(row["pedidos_pendentes"]),
            "pedidos_aprovados": int(row["pedidos_aprovados"]),
            "pedidos_cancelados": int(row["pedidos_cancelados"]),
        }
