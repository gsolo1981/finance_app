"""

# -----------------------------------------------------------------------------
# app/core/use_cases/get_stock_data.py
# -----------------------------------------------------------------------------
"""
'''
Caso de uso: Obtener datos de una acción
'''

import logging
from datetime import date
from typing import Optional

from app.core.interfaces.data_source_interface import DataSourceInterface, DataSourceError
from app.core.entities.stock_data import StockData


logger = logging.getLogger(__name__)


class GetStockDataRequest:
    '''Request para obtener datos de stock'''
    
    def __init__(
        self,
        symbol: str,
        start_date: date,
        end_date: date,
        api_key: Optional[str] = None
    ):
        self.symbol = symbol.upper().strip()
        self.start_date = start_date
        self.end_date = end_date
        self.api_key = api_key
        
        # Validaciones
        if not self.symbol:
            raise ValueError("El símbolo no puede estar vacío")
        if self.start_date >= self.end_date:
            raise ValueError("La fecha de inicio debe ser anterior a la fecha de fin")


class GetStockDataResponse:
    '''Response para obtener datos de stock'''
    
    def __init__(self, success: bool, data: Optional[StockData] = None, message: str = ""):
        self.success = success
        self.data = data
        self.message = message


class GetStockDataUseCase:
    '''Caso de uso para obtener datos de una acción'''
    
    def __init__(self, data_source: DataSourceInterface):
        self.data_source = data_source
    
    async def execute(self, request: GetStockDataRequest) -> GetStockDataResponse:
        '''Ejecutar el caso de uso'''
        
        try:
            logger.info(f"Ejecutando GetStockData para {request.symbol}")
            
            # Obtener datos de la fuente
            stock_data = await self.data_source.get_stock_data(
                symbol=request.symbol,
                start_date=request.start_date,
                end_date=request.end_date,
                api_key=request.api_key
            )
            
            message = f"Datos obtenidos exitosamente: {len(stock_data.prices)} registros"
            
            return GetStockDataResponse(
                success=True,
                data=stock_data,
                message=message
            )
            
        except DataSourceError as e:
            logger.error(f"Error en fuente de datos: {str(e)}")
            return GetStockDataResponse(
                success=False,
                message=str(e)
            )
        except Exception as e:
            logger.error(f"Error inesperado: {str(e)}")
            return GetStockDataResponse(
                success=False,
                message=f"Error inesperado: {str(e)}"
            )