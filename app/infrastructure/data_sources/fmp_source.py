"""

# -----------------------------------------------------------------------------
# app/infrastructure/data_sources/fmp_source.py
# -----------------------------------------------------------------------------
"""
'''
Implementación de Financial Modeling Prep como fuente de datos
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


class FMPSource(DataSourceInterface):
    '''Fuente de datos usando Financial Modeling Prep API'''
    
    def __init__(self):
        self.source_name = "Financial Modeling Prep"
        self.base_url = "https://financialmodelingprep.com/api/v3"
        self.settings = get_settings()
    
    async def get_stock_data(
        self,
        symbol: str,
        start_date: date,
        end_date: date,
        api_key: Optional[str] = None
    ) -> StockData:
        '''Obtener datos de FMP'''
        
        try:
            # Usar API key proporcionada o de configuración
            key = api_key or self.settings.fmp_api_key or "demo"
            
            logger.info(f"Obteniendo datos de {symbol} desde FMP: {start_date} a {end_date}")
            
            # URL y parámetros
            url = f"{self.base_url}/historical-price-full/{symbol}"
            params = {
                'from': start_date.isoformat(),
                'to': end_date.isoformat(),
                'apikey': key
            }
            
            # Realizar request
            response = requests.get(url, params=params, timeout=30)
            response.raise_for_status()
            data = response.json()
            
            # Validar respuesta
            if "Error Message" in data:
                raise DataSourceError(f"Error en FMP: {data['Error Message']}")
            
            historical = data.get("historical", [])
            if not historical:
                raise DataSourceError("No se encontraron datos en FMP")
            
            # Convertir datos (FMP devuelve en orden descendente)
            prices = []
            for record in reversed(historical):
                price_date = datetime.strptime(record['date'], '%Y-%m-%d').date()
                
                price = StockPrice(
                    date=price_date,
                    open=Decimal(str(record['open'])),
                    high=Decimal(str(record['high'])),
                    low=Decimal(str(record['low'])),
                    close=Decimal(str(record['close'])),
                    volume=int(record['volume'])
                )
                prices.append(price)
            
            # Crear StockData
            stock_data = StockData(
                symbol=symbol.upper(),
                prices=prices,
                source=self.source_name,
                retrieved_at=datetime.now()
            )
            
            logger.info(f"Datos de FMP obtenidos exitosamente: {len(prices)} registros")
            return stock_data
            
        except requests.exceptions.RequestException as e:
            logger.error(f"Error de conexión con FMP: {str(e)}")
            raise DataSourceError(f"Error de conexión con FMP: {str(e)}")
        except Exception as e:
            logger.error(f"Error en FMP: {str(e)}")
            raise DataSourceError(f"Error en FMP: {str(e)}")
    
    def get_source_name(self) -> str:
        return self.source_name
    
    def requires_api_key(self) -> bool:
        return True