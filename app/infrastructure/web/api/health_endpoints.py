"""

# -----------------------------------------------------------------------------
# app/infrastructure/web/api/health_endpoints.py
# -----------------------------------------------------------------------------
"""
'''
Endpoints de health check
'''

from datetime import datetime
from flask import Blueprint, jsonify


# Crear blueprint
health_bp = Blueprint('health', __name__)


@health_bp.route('/api/health')
def health_check():
    '''Health check endpoint'''
    return jsonify({
        'status': 'OK',
        'message': 'Finance App funcionando correctamente',
        'timestamp': datetime.now().isoformat(),
        'version': '1.0.0'
    })


@health_bp.route('/api/status')
def status():
    '''Status endpoint con más detalles'''
    return jsonify({
        'status': 'healthy',
        'services': {
            'api': 'running',
            'data_sources': ['yfinance']
        },
        'timestamp': datetime.now().isoformat()
    })