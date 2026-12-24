"""Request-scoped SQLite connection management, schema initialization, and seeding."""

from __future__ import annotations

import logging
import os
import sqlite3
from typing import Optional

from flask import Flask, current_app, g

from config.constants import ADMIN_USER_ROLE, DEFAULT_USER_ROLE, ORDER_STATUS_PENDING
from utils.security import hash_password

logger = logging.getLogger(__name__)

SCHEMA_STATEMENTS = (
    """
    CREATE TABLE IF NOT EXISTS produtos (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        nome TEXT NOT NULL,
        descricao TEXT NOT NULL DEFAULT '',
        preco REAL NOT NULL CHECK (preco >= 0),
        estoque INTEGER NOT NULL CHECK (estoque >= 0),
        categoria TEXT NOT NULL DEFAULT 'geral',
        ativo INTEGER NOT NULL DEFAULT 1,
        criado_em TIMESTAMP DEFAULT CURRENT_TIMESTAMP
    )
    """,
    """
    CREATE TABLE IF NOT EXISTS usuarios (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        nome TEXT NOT NULL,
        email TEXT NOT NULL UNIQUE,
        senha TEXT NOT NULL,
        tipo TEXT NOT NULL DEFAULT 'cliente',
        criado_em TIMESTAMP DEFAULT CURRENT_TIMESTAMP
    )
    """,
    f"""
    CREATE TABLE IF NOT EXISTS pedidos (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        usuario_id INTEGER NOT NULL,
        status TEXT NOT NULL DEFAULT '{ORDER_STATUS_PENDING}',
        total REAL NOT NULL CHECK (total >= 0),
        criado_em TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
        FOREIGN KEY (usuario_id) REFERENCES usuarios(id) ON DELETE CASCADE
    )
    """,
    """
    CREATE TABLE IF NOT EXISTS itens_pedido (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        pedido_id INTEGER NOT NULL,
        produto_id INTEGER NOT NULL,
        quantidade INTEGER NOT NULL CHECK (quantidade > 0),
        preco_unitario REAL NOT NULL CHECK (preco_unitario >= 0),
        FOREIGN KEY (pedido_id) REFERENCES pedidos(id) ON DELETE CASCADE,
        FOREIGN KEY (produto_id) REFERENCES produtos(id) ON DELETE RESTRICT
    )
    """,
)

SEED_PRODUCTS = (
    ("Notebook Gamer", "Notebook potente para jogos", 5999.99, 10, "informatica"),
    ("Mouse Wireless", "Mouse sem fio ergonômico", 89.90, 50, "informatica"),
    ("Teclado Mecânico", "Teclado mecânico RGB", 299.90, 30, "informatica"),
    ("Monitor 27''", "Monitor 27 polegadas 144hz", 1899.90, 15, "informatica"),
    ("Headset Gamer", "Headset com microfone", 199.90, 25, "informatica"),
    ("Cadeira Gamer", "Cadeira ergonômica", 1299.90, 8, "moveis"),
    ("Webcam HD", "Webcam 1080p", 249.90, 20, "informatica"),
    ("Hub USB", "Hub USB 3.0 7 portas", 79.90, 40, "informatica"),
    ("SSD 1TB", "SSD NVMe 1TB", 449.90, 35, "informatica"),
    ("Camiseta Dev", "Camiseta estampa código", 59.90, 100, "vestuario"),
)


def _create_connection(db_path: str) -> sqlite3.Connection:
    connection = sqlite3.connect(db_path)
    connection.row_factory = sqlite3.Row
    connection.execute("PRAGMA foreign_keys = ON")
    return connection


def get_db() -> sqlite3.Connection:
    """Return a request-scoped SQLite connection stored on Flask's g object."""
    if "db" not in g:
        db_path = current_app.config["DATABASE_PATH"]
        g.db = _create_connection(db_path)
    return g.db


def close_db(exception: Optional[BaseException] = None) -> None:
    """Close the request-scoped SQLite connection at the end of the app context."""
    db_connection = g.pop("db", None)
    if db_connection is not None:
        db_connection.close()


def _build_seed_users() -> list[tuple[str, str, str, str]]:
    admin_password = os.environ.get("SEED_ADMIN_PASSWORD", "admin123")
    demo_password_1 = os.environ.get("SEED_DEMO_USER1_PASSWORD", "123456")
    demo_password_2 = os.environ.get("SEED_DEMO_USER2_PASSWORD", "senha123")
    return [
        ("Admin", "admin@loja.com", hash_password(admin_password), ADMIN_USER_ROLE),
        ("João Silva", "joao@email.com", hash_password(demo_password_1), DEFAULT_USER_ROLE),
        ("Maria Santos", "maria@email.com", hash_password(demo_password_2), DEFAULT_USER_ROLE),
    ]


def seed_db(connection: sqlite3.Connection) -> None:
    """Populate initial demo products and users if tables are empty."""
    cursor = connection.cursor()
    cursor.execute("SELECT COUNT(*) FROM produtos")
    if cursor.fetchone()[0] == 0:
        cursor.executemany(
            "INSERT INTO produtos (nome, descricao, preco, estoque, categoria) VALUES (?, ?, ?, ?, ?)",
            SEED_PRODUCTS,
        )

    cursor.execute("SELECT COUNT(*) FROM usuarios")
    if cursor.fetchone()[0] == 0:
        cursor.executemany(
            "INSERT INTO usuarios (nome, email, senha, tipo) VALUES (?, ?, ?, ?)",
            _build_seed_users(),
        )

    connection.commit()


def init_db(db_path: str, seed: bool = True) -> None:
    """Initialize database tables with referential integrity and optional seed data."""
    connection = _create_connection(db_path)
    try:
        cursor = connection.cursor()
        for statement in SCHEMA_STATEMENTS:
            cursor.execute(statement)
        connection.commit()
        if seed:
            seed_db(connection)
        logger.info("Database initialized successfully")
    finally:
        connection.close()


def init_app(app: Flask) -> None:
    """Bind database lifecycle hooks and initialize schema on app creation."""
    app.teardown_appcontext(close_db)
    init_db(app.config["DATABASE_PATH"], seed=app.config.get("SEED_DATABASE", True))
