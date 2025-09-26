
import logging
from datetime import date
from typing import List, Optional, Dict
import json

from app.core.interfaces.repository_interface import RepositoryInterface, RepositoryError
from app.core.entities.stock_data import StockData


logger = logging.getLogger(__name__)


class InMemoryStockRepository(RepositoryInterface):
    '''Repositorio en memoria para datos de stock'''
    
    def __init__(self):
        self._storage: Dict[str, Dict[str, StockData]] = {}
    
    async def save_stock_data(self, stock_data: StockData) -> bool:
        '''Guardar datos de stock en memoria'''
        try:
            symbol = stock_data.symbol
            date_key = f"{stock_data.earliest_price.date}_{stock_data.latest_price.date}"
            
            if symbol not in self._storage:
                self._storage[symbol] = {}
            
            self._storage[symbol][date_key] = stock_data
            logger.info(f"Datos guardados para {symbol}: {date_key}")
            return True
            
        except Exception as e:
            logger.error(f"Error guardando datos: {str(e)}")
            raise RepositoryError(f"Error guardando datos: {str(e)}")
    
    async def get_stock_data(
        self, 
        symbol: str, 
        start_date: date, 
        end_date: date
    ) -> Optional[StockData]:
        '''Obtener datos de stock de memoria'''
        try:
            if symbol not in self._storage:
                return None
            
            # Buscar datos que cubran el rango solicitado
            for date_key, stock_data in self._storage[symbol].items():
                data_start = stock_data.earliest_price.date
                data_end = stock_data.latest_price.date
                
                if data_start <= start_date and data_end >= end_date:
                    # Filtrar precios por el rango exacto
                    filtered_prices = stock_data.get_prices_in_range(start_date, end_date)
                    
                    if filtered_prices:
                        return StockData(
                            symbol=stock_data.symbol,
                            prices=filtered_prices,
                            source=f"{stock_data.source} (cached)",
                            retrieved_at=stock_data.retrieved_at
                        )
            
            return None
            
        except Exception as e:
            logger.error(f"Error obteniendo datos: {str(e)}")
            raise RepositoryError(f"Error obteniendo datos: {str(e)}")
    
    async def delete_stock_data(self, symbol: str, date: date) -> bool:
        '''Eliminar datos de stock'''
        try:
            if symbol in self._storage:
                # Encontrar y eliminar por fecha
                to_delete = []
                for date_key, stock_data in self._storage[symbol].items():
                    if stock_data.earliest_price.date <= date <= stock_data.latest_price.date:
                        to_delete.append(date_key)
                
                for key in to_delete:
                    del self._storage[symbol][key]
                
                return len(to_delete) > 0
            
            return False
            
        except Exception as e:
            logger.error(f"Error eliminando datos: {str(e)}")
            raise RepositoryError(f"Error eliminando datos: {str(e)}")
    
    async def get_available_symbols(self) -> List[str]:
        '''Obtener símbolos disponibles'''
        return list(self._storage.keys())


class FileStockRepository(RepositoryInterface):
    '''Repositorio basado en archivos JSON'''
    
    def __init__(self, storage_path: str = "data/stocks"):
        self.storage_path = storage_path
        import os
        os.makedirs(storage_path, exist_ok=True)
    
    async def save_stock_data(self, stock_data: StockData) -> bool:
        '''Guardar en archivo JSON'''
        try:
            import os
            from datetime import datetime
            
            filename = f"{stock_data.symbol}_{stock_data.earliest_price.date}_{stock_data.latest_price.date}.json"
            filepath = os.path.join(self.storage_path, filename)
            
            # Convertir a formato serializable
            data = {
                'symbol': stock_data.symbol,
                'source': stock_data.source,
                'retrieved_at': stock_data.retrieved_at.isoformat(),
                'prices': [
                    {
                        'date': price.date.isoformat(),
                        'open': str(price.open),
                        'high': str(price.high),
                        'low': str(price.low),
                        'close': str(price.close),
                        'volume': price.volume
                    }
                    for price in stock_data.prices
                ]
            }
            
            with open(filepath, 'w') as f:
                json.dump(data, f, indent=2)
            
            logger.info(f"Datos guardados en {filepath}")
            return True
            
        except Exception as e:
            logger.error(f"Error guardando archivo: {str(e)}")
            raise RepositoryError(f"Error guardando archivo: {str(e)}")
    
    async def get_stock_data(
        self, 
        symbol: str, 
        start_date: date, 
        end_date: date
    ) -> Optional[StockData]:
        '''Obtener de archivo JSON'''
        # Implementación similar pero leyendo archivos
        # ... (por brevedad, implementación básica)
        return None
    
    async def delete_stock_data(self, symbol: str, date: date) -> bool:
        '''Eliminar archivos'''
        # ... implementación
        return False
    
    async def get_available_symbols(self) -> List[str]:
        '''Obtener símbolos de archivos'''
        # ... implementación
        return []