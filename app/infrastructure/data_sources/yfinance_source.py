"""

# -----------------------------------------------------------------------------
# app/infrastructure/data_sources/yfinance_source.py
# -----------------------------------------------------------------------------
"""
'''
Implementación de fuente de datos usando yfinance
'''

import logging
from datetime import date, datetime
from typing import Optional
from decimal import Decimal

import yfinance as yf

from app.core.interfaces.data_source_interface import DataSourceInterface, DataSourceError
from app.core.entities.stock_data import StockData, StockPrice


logger = logging.getLogger(__name__)


class YFinanceSource(DataSourceInterface):
    '''Fuente de datos usando yfinance'''
    
    def __init__(self):
        self.source_name = "yfinance"
    
    async def get_stock_data(
        self,
        symbol: str,
        start_date: date,
        end_date: date,
        api_key: Optional[str] = None
    ) -> StockData:
        '''Obtener datos de yfinance'''
        
        try:
            logger.info(f"Obteniendo datos de {symbol} desde yfinance: {start_date} a {end_date}")
            
            # Crear ticker
            ticker = yf.Ticker(symbol)
            
            # Obtener datos históricos
            data = ticker.history(start=start_date, end=end_date)
            
            if data.empty:
                raise DataSourceError(f"No se encontraron datos para {symbol} en el período especificado")
            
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
            
            logger.info(f"Datos obtenidos exitosamente: {len(prices)} registros")
            return stock_data
            
        except Exception as e:
            logger.error(f"Error obteniendo datos de yfinance: {str(e)}")
            raise DataSourceError(f"Error en yfinance: {str(e)}")
    
    def get_source_name(self) -> str:
        '''Nombre de la fuente'''
        return self.source_name
    
    def requires_api_key(self) -> bool:
        '''yfinance no requiere API key'''
        return False