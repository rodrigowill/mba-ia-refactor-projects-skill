"""Administrative data-access model."""

from __future__ import annotations

from database import get_db


class AdminModel:
    """Encapsulates safe transactional administrative database operations."""

    @staticmethod
    def reset_database() -> None:
        db = get_db()
        try:
            db.execute("DELETE FROM itens_pedido")
            db.execute("DELETE FROM pedidos")
            db.execute("DELETE FROM produtos")
            db.execute("DELETE FROM usuarios")
            db.commit()
        except Exception:
            db.rollback()
            raise
