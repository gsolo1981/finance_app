"""
# -----------------------------------------------------------------------------
# app/infrastructure/data_sources/alpha_vantage_source.py
# -----------------------------------------------------------------------------
"""
'''
Implementación de Alpha Vantage como fuente de datos
'''

import logging
import requests
from datetime import date, datetime
from typing import Optional
from decimal import Decimal

from app.core.interfaces.data_source_interface import DataSourceInterface, DataSourceError
from app.core.entities.stock_data import StockData, StockPrice
from app.infrastructure.config.settings import get_settings


logger = logging.getLogger(__name__)


class AlphaVantageSource(DataSourceInterface):
    '''Fuente de datos usando Alpha Vantage API'''
    
    def __init__(self):
        self.source_name = "Alpha Vantage"
        self.base_url = "https://www.alphavantage.co/query"
        self.settings = get_settings()
    
    async def get_stock_data(
        self,
        symbol: str,
        start_date: date,
        end_date: date,
        api_key: Optional[str] = None
    ) -> StockData:
        '''Obtener datos de Alpha Vantage'''
        
        try:
            # Usar API key proporcionada o de configuración
            key = api_key or self.settings.alpha_vantage_api_key or "demo"
            
            logger.info(f"Obteniendo datos de {symbol} desde Alpha Vantage: {start_date} a {end_date}")
            
            # Parámetros para la API
            params = {
                'function': 'TIME_SERIES_DAILY',
                'symbol': symbol,
                'apikey': key,
                'outputsize': 'full'
            }
            
            # Realizar request
            response = requests.get(self.base_url, params=params, timeout=30)
            response.raise_for_status()
            data = response.json()
            
            # Validar respuesta
            if "Error Message" in data:
                raise DataSourceError(f"Error en Alpha Vantage: {data['Error Message']}")
            
            if "Note" in data:
                raise DataSourceError("Límite de requests alcanzado en Alpha Vantage")
            
            time_series = data.get("Time Series (Daily)", {})
            if not time_series:
                raise DataSourceError("No se encontraron datos en Alpha Vantage")
            
            # Filtrar y convertir datos
            prices = []
            for date_str, values in time_series.items():
                price_date = datetime.strptime(date_str, '%Y-%m-%d').date()
                
                # Filtrar por rango de fechas
                if start_date <= price_date <= end_date:
                    price = StockPrice(
                        date=price_date,
                        open=Decimal(values['1. open']),
                        high=Decimal(values['2. high']),
                        low=Decimal(values['3. low']),
                        close=Decimal(values['4. close']),
                        volume=int(values['5. volume'])
                    )
                    prices.append(price)
            
            if not prices:
                raise DataSourceError("No se encontraron datos en el rango de fechas especificado")
            
            # Ordenar por fecha
            prices.sort(key=lambda p: p.date)
            
            # Crear StockData
            stock_data = StockData(
                symbol=symbol.upper(),
                prices=prices,
                source=self.source_name,
                retrieved_at=datetime.now()
            )
            
            logger.info(f"Datos de Alpha Vantage obtenidos exitosamente: {len(prices)} registros")
            return stock_data
            
        except requests.exceptions.RequestException as e:
            logger.error(f"Error de conexión con Alpha Vantage: {str(e)}")
            raise DataSourceError(f"Error de conexión con Alpha Vantage: {str(e)}")
        except Exception as e:
            logger.error(f"Error en Alpha Vantage: {str(e)}")
            raise DataSourceError(f"Error en Alpha Vantage: {str(e)}")
    
    def get_source_name(self) -> str:
        return self.source_name
    
    def requires_api_key(self) -> bool:
        return True