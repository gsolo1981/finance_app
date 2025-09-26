"""
# -----------------------------------------------------------------------------
# app/infrastructure/config/settings.py
# -----------------------------------------------------------------------------
"""
'''
Configuración de la aplicación
'''

import os
from typing import Optional
from pydantic_settings import BaseSettings  # CORRECTO


class Settings(BaseSettings):
    '''Configuración de la aplicación usando Pydantic'''
    
    # Aplicación
    debug: bool = True
    port: int = 5000
    host: str = "0.0.0.0"
    
    # API Keys
    alpha_vantage_api_key: Optional[str] = None
    fmp_api_key: Optional[str] = None
    quandl_api_key: Optional[str] = None
    
    # Base de datos
    database_url: str = "sqlite:///finance_app.db"
    
    # Cache
    redis_url: Optional[str] = None
    
    # Logging
    log_level: str = "INFO"
    
    class Config:
        env_file = ".env"
        case_sensitive = False


# Singleton para configuración
_settings: Optional[Settings] = None

def get_settings() -> Settings:
    '''Obtener configuración singleton'''
    global _settings
    if _settings is None:
        _settings = Settings()
    return _settings