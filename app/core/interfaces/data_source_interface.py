"""
# -----------------------------------------------------------------------------
# app/core/interfaces/data_source_interface.py - Contrato para fuentes de datos
# -----------------------------------------------------------------------------
"""
'''
Interfaces para las fuentes de datos
'''

from abc import ABC, abstractmethod
from datetime import date
from typing import Optional
from app.core.entities.stock_data import StockData


class DataSourceInterface(ABC):
    '''Contrato que deben cumplir todas las fuentes de datos'''
    
    @abstractmethod
    async def get_stock_data(
        self,
        symbol: str,
        start_date: date,
        end_date: date,
        api_key: Optional[str] = None
    ) -> StockData:
        '''
        Obtener datos de una acción
        
        Args:
            symbol: Símbolo de la acción (ej: 'INTC')
            start_date: Fecha de inicio
            end_date: Fecha de fin
            api_key: Clave API si es requerida
            
        Returns:
            StockData: Datos de la acción
            
        Raises:
            DataSourceError: Error al obtener los datos
        '''
        pass
    
    @abstractmethod
    def get_source_name(self) -> str:
        '''Nombre de la fuente de datos'''
        pass
    
    @abstractmethod
    def requires_api_key(self) -> bool:
        '''Si la fuente requiere API key'''
        pass


class DataSourceError(Exception):
    '''Excepción para errores en fuentes de datos'''
    pass