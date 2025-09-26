"""
# -----------------------------------------------------------------------------
# run.py - Punto de entrada principal
# -----------------------------------------------------------------------------
"""
#!/usr/bin/env python3
'''
Punto de entrada principal de la aplicación
'''

import os
import sys

# Agregar el directorio app al path
sys.path.insert(0, os.path.join(os.path.dirname(__file__), 'app'))

from app import create_app

if __name__ == '__main__':
    # Cargar variables de entorno
    from dotenv import load_dotenv
    load_dotenv()
    
    # Crear aplicación
    app = create_app()
    
    # Configuración
    debug_mode = os.getenv('DEBUG', 'True').lower() == 'true'
    port = int(os.getenv('PORT', 5000))
    host = os.getenv('HOST', '0.0.0.0')
    
    print("🚀 Finance App iniciando...")
    print(f"📍 URL: http://{host}:{port}")
    print(f"🔧 Debug: {debug_mode}")
    
    # Ejecutar aplicación
    app.run(
        debug=debug_mode,
        host=host,
        port=port
    )