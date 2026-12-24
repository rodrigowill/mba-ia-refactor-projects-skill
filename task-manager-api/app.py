"""Thin Flask composition root and application factory."""
import logging
from flask import Flask
from flask_cors import CORS

from config.settings import Settings
from database import init_db
from middlewares.error_handler import register_error_handlers
import models  # noqa: F401 — ensure ORM models are registered before create_all
from routes import register_blueprints


def _configure_logging(level_name):
    level = getattr(logging, level_name, logging.INFO)
    logging.basicConfig(
        level=level,
        format='%(asctime)s [%(levelname)s] %(name)s: %(message)s',
    )


def create_app(config_object=Settings):
    """Build and configure the Flask MVC application."""
    app = Flask(__name__)
    app.config.from_object(config_object)

    _configure_logging(app.config.get('LOG_LEVEL', 'INFO'))
    CORS(app)
    init_db(app)
    register_blueprints(app)
    register_error_handlers(app)

    return app


if __name__ == '__main__':
    application = create_app()
    application.run(
        debug=application.config['DEBUG'],
        host=application.config['HOST'],
        port=application.config['PORT'],
    )
