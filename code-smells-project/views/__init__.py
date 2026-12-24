"""HTTP views / Blueprints registration package."""

from __future__ import annotations

from flask import Flask

from views.admin_routes import admin_bp
from views.health_routes import health_bp
from views.pedido_routes import pedido_bp
from views.produto_routes import produto_bp
from views.relatorio_routes import relatorio_bp
from views.usuario_routes import usuario_bp


def register_routes(app: Flask) -> None:
    """Register all domain Blueprints on the Flask application."""
    app.register_blueprint(health_bp)
    app.register_blueprint(produto_bp)
    app.register_blueprint(usuario_bp)
    app.register_blueprint(pedido_bp)
    app.register_blueprint(relatorio_bp)
    app.register_blueprint(admin_bp)
