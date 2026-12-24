"""Health and root metadata controller."""
from flask import jsonify

from config.constants import API_NAME, API_VERSION
from utils.helpers import format_timestamp, utc_now


def get_health():
    return jsonify({
        'status': 'ok',
        'timestamp': format_timestamp(utc_now()),
    }), 200


def get_index():
    return jsonify({
        'message': API_NAME,
        'version': API_VERSION,
    }), 200
