"""Health-check data-access model."""

from __future__ import annotations

from database import get_db


class HealthModel:
    """Queries database health and entity counts."""

    @staticmethod
    def obter_contagens() -> dict[str, int]:
        db = get_db()
        row = db.execute(
            """
            SELECT
                (SELECT COUNT(*) FROM produtos) AS produtos,
                (SELECT COUNT(*) FROM usuarios) AS usuarios,
                (SELECT COUNT(*) FROM pedidos) AS pedidos
            """
        ).fetchone()
        return {
            "produtos": int(row["produtos"]),
            "usuarios": int(row["usuarios"]),
            "pedidos": int(row["pedidos"]),
        }
