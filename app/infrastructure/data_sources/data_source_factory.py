"""

# -----------------------------------------------------------------------------
# app/infrastructure/data_sources/data_source_factory.py - ACTUALIZADO
# -----------------------------------------------------------------------------
"""
'''
Factory actualizado con todas las fuentes de datos
'''

from enum import Enum
from typing import Dict, Type

from app.core.interfaces.data_source_interface import DataSourceInterface
from app.infrastructure.data_sources.yfinance_source import YFinanceSource
from app.infrastructure.data_sources.alpha_vantage_source import AlphaVantageSource
from app.infrastructure.data_sources.fmp_source import FMPSource
from app.infrastructure.data_sources.pandas_datareader_source import PandasDataReaderSource


class DataSourceType(Enum):
    '''Tipos de fuentes de datos disponibles'''
    YFINANCE = "yfinance"
    ALPHA_VANTAGE = "alpha_vantage"
    PANDAS_DATAREADER = "pandas_datareader"
    FMP = "fmp"


class DataSourceFactory:
    '''Factory para crear instancias de fuentes de datos'''
    
    _sources: Dict[DataSourceType, Type[DataSourceInterface]] = {
        DataSourceType.YFINANCE: YFinanceSource,
        DataSourceType.ALPHA_VANTAGE: AlphaVantageSource,
        DataSourceType.FMP: FMPSource,
        DataSourceType.PANDAS_DATAREADER: PandasDataReaderSource,
    }
    
    @classmethod
    def create(cls, source_type: DataSourceType) -> DataSourceInterface:
        '''Crear una instancia de fuente de datos'''
        
        if source_type not in cls._sources:
            raise ValueError(f"Fuente de datos no soportada: {source_type}")
        
        source_class = cls._sources[source_type]
        return source_class()
    
    @classmethod
    def get_available_sources(cls) -> list[DataSourceType]:
        '''Obtener fuentes de datos disponibles'''
        return list(cls._sources.keys())
    
    @classmethod
    def get_source_info(cls, source_type: DataSourceType) -> dict:
        '''Obtener información de una fuente de datos'''
        if source_type not in cls._sources:
            raise ValueError(f"Fuente no encontrada: {source_type}")
        
        # Crear instancia temporal para obtener info
        source = cls.create(source_type)
        
        return {
            'name': source.get_source_name(),
            'type': source_type.value,
            'requires_api_key': source.requires_api_key()
        }
    
    @classmethod
    def get_all_sources_info(cls) -> dict:
        '''Obtener información de todas las fuentes'''
        return {
            source_type.value: cls.get_source_info(source_type)
            for source_type in cls._sources.keys()
        }