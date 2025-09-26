"""

# -----------------------------------------------------------------------------
# app/infrastructure/data_sources/pandas_datareader_source.py
# -----------------------------------------------------------------------------
"""
'''
Implementación de pandas_datareader como fuente de datos
'''

import logging
from datetime import date, datetime
from typing import Optional
from decimal import Decimal

from app.core.interfaces.data_source_interface import DataSourceInterface, DataSourceError
from app.core.entities.stock_data import StockData, StockPrice


logger = logging.getLogger(__name__)


class PandasDataReaderSource(DataSourceInterface):
    '''Fuente de datos usando pandas_datareader'''
    
    def __init__(self):
        self.source_name = "pandas_datareader"
    
    async def get_stock_data(
        self,
        symbol: str,
        start_date: date,
        end_date: date,
        api_key: Optional[str] = None
    ) -> StockData:
        '''Obtener datos de pandas_datareader'''
        
        try:
            import pandas_datareader.data as web
            
            logger.info(f"Obteniendo datos de {symbol} desde pandas_datareader: {start_date} a {end_date}")
            
            # Obtener datos de Yahoo Finance via pandas_datareader
            data = web.DataReader(symbol, 'yahoo', start_date, end_date)
            
            if data.empty:
                raise DataSourceError("No se encontraron datos con pandas_datareader")
            
            # Convertir a nuestras entidades
            prices = []
            for date_idx, row in data.iterrows():
                price = StockPrice(
                    date=date_idx.date(),
                    open=Decimal(str(round(float(row['Open']), 2))),
                    high=Decimal(str(round(float(row['High']), 2))),
                    low=Decimal(str(round(float(row['Low']), 2))),
                    close=Decimal(str(round(float(row['Close']), 2))),
                    volume=int(row['Volume'])
                )
                prices.append(price)
            
            # Crear StockData
            stock_data = StockData(
                symbol=symbol.upper(),
                prices=prices,
                source=self.source_name,
                retrieved_at=datetime.now()
            )
            
            logger.info(f"Datos de pandas_datareader obtenidos exitosamente: {len(prices)} registros")
            return stock_data
            
        except ImportError:
            raise DataSourceError("pandas_datareader no está instalado")
        except Exception as e:
            logger.error(f"Error en pandas_datareader: {str(e)}")
            raise DataSourceError(f"Error en pandas_datareader: {str(e)}")
    
    def get_source_name(self) -> str:
        return self.source_name
    
    def requires_api_key(self) -> bool:
        return False