"""Health and metadata HTTP routes."""
from flask import Blueprint

from controllers import health_controller

health_bp = Blueprint('health', __name__)


@health_bp.route('/health', methods=['GET'])
def health():
    return health_controller.get_health()


@health_bp.route('/', methods=['GET'])
def index():
    return health_controller.get_index()
