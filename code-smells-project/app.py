"""Thin Flask application factory and entry point."""

from __future__ import annotations

import logging
from typing import Any, Optional

from flask import Flask
from flask_cors import CORS

from config.settings import Settings
from database import init_app as init_database
from middlewares.error_handler import register_error_handlers
from views import register_routes


def _configure_logging(level_name: str) -> None:
    level = getattr(logging, level_name, logging.INFO)
    logging.basicConfig(
        level=level,
        format="%(asctime)s [%(levelname)s] %(name)s: %(message)s",
    )


def create_app(config_overrides: Optional[dict[str, Any]] = None) -> Flask:
    """Create and configure the Flask MVC application."""
    flask_app = Flask(__name__)
    flask_app.config.from_object(Settings)
    if config_overrides:
        flask_app.config.update(config_overrides)

    _configure_logging(flask_app.config["LOG_LEVEL"])
    CORS(flask_app, origins=flask_app.config["CORS_ORIGINS"])

    init_database(flask_app)
    register_routes(flask_app)
    register_error_handlers(flask_app)

    return flask_app


app = create_app()


if __name__ == "__main__":
    logger = logging.getLogger(__name__)
    logger.info("Servidor iniciado em http://%s:%s", Settings.HOST, Settings.PORT)
    app.run(host=Settings.HOST, port=Settings.PORT, debug=Settings.DEBUG)
