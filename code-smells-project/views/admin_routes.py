"""Administrative HTTP routes Blueprint protected by admin authentication."""

from flask import Blueprint

from controllers import admin_controller
from middlewares.auth_middleware import require_admin

admin_bp = Blueprint("admin", __name__)

admin_bp.add_url_rule(
    "/admin/reset-db",
    "reset_database",
    require_admin(admin_controller.reset_database),
    methods=["POST"],
)
admin_bp.add_url_rule(
    "/admin/query",
    "executar_query",
    require_admin(admin_controller.executar_query),
    methods=["POST"],
)
