
from abc import ABC, abstractmethod
from typing import List, Optional
from datetime import date

from app.core.entities.stock_data import StockData


class RepositoryInterface(ABC):
    '''Contrato para repositorios de datos'''
    
    @abstractmethod
    async def save_stock_data(self, stock_data: StockData) -> bool:
        '''Guardar datos de stock'''
        pass
    
    @abstractmethod
    async def get_stock_data(
        self, 
        symbol: str, 
        start_date: date, 
        end_date: date
    ) -> Optional[StockData]:
        '''Obtener datos de stock guardados'''
        pass
    
    @abstractmethod
    async def delete_stock_data(self, symbol: str, date: date) -> bool:
        '''Eliminar datos de stock'''
        pass
    
    @abstractmethod
    async def get_available_symbols(self) -> List[str]:
        '''Obtener símbolos disponibles'''
        pass


class RepositoryError(Exception):
    '''Excepción para errores de repositorio'''
    pass