import logging
import sys
from logging.handlers import RotatingFileHandler

def setup_logging():
    """Configura el sistema de logging de la aplicación"""
    
    # Crear logger principal
    logger = logging.getLogger()
    logger.setLevel(logging.INFO)
    
    # Formato del log
    formatter = logging.Formatter(
        '%(asctime)s - %(name)s - %(levelname)s - %(message)s'
    )
    
    # Handler para consola
    console_handler = logging.StreamHandler(sys.stdout)
    console_handler.setFormatter(formatter)
    logger.addHandler(console_handler)
    
    # Handler para archivo (opcional)
    try:
        file_handler = RotatingFileHandler(
            'finance_app.log',
            maxBytes=1024 * 1024,  # 1MB
            backupCount=5
        )
        file_handler.setFormatter(formatter)
        logger.addHandler(file_handler)
    except Exception as e:
        print(f"No se pudo crear el archivo de log: {e}")