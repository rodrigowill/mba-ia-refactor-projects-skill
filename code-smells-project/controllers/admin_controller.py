"""Administrative operations controller."""

from __future__ import annotations

import logging

from middlewares.error_handler import ForbiddenError
from models.admin_model import AdminModel
from utils.responses import success_response

logger = logging.getLogger(__name__)


def reset_database():
    AdminModel.reset_database()
    logger.warning("Banco de dados resetado por administrador autenticado")
    return success_response(status_code=200, mensagem="Banco de dados resetado")


def executar_query():
    raise ForbiddenError(
        "Execução arbitrária de SQL está desabilitada por motivos de segurança"
    )
