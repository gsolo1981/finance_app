
"""

# -----------------------------------------------------------------------------
# app/adapters/stock_controller.py - ACTUALIZADO
# -----------------------------------------------------------------------------
"""
'''
Controlador actualizado con múltiples fuentes
'''

import logging
from datetime import datetime
from typing import Dict, Any, List

from app.core.use_cases.get_stock_data import GetStockDataUseCase, GetStockDataRequest
from app.core.use_cases.compare_sources import CompareSourcesUseCase, CompareSourcesRequest
from app.infrastructure.data_sources.data_source_factory import DataSourceFactory, DataSourceType
from app.adapters.data_transformer import StockDataTransformer


logger = logging.getLogger(__name__)


class StockController:
    '''Controlador actualizado para múltiples fuentes'''
    
    def __init__(self):
        self.transformer = StockDataTransformer()
        self.compare_use_case = CompareSourcesUseCase()
    
    async def get_stock_data(
        self,
        symbol: str,
        start_date_str: str,
        end_date_str: str,
        source_type: str = "yfinance",
        api_key: str = None
    ) -> Dict[str, Any]:
        '''Obtener datos de una fuente específica'''
        
        try:
            # Parsear fechas
            start_date = datetime.strptime(start_date_str, '%Y-%m-%d').date()
            end_date = datetime.strptime(end_date_str, '%Y-%m-%d').date()
            
            # Crear fuente de datos
            source_enum = DataSourceType(source_type)
            data_source = DataSourceFactory.create(source_enum)
            use_case = GetStockDataUseCase(data_source)
            
            # Crear request
            request = GetStockDataRequest(
                symbol=symbol,
                start_date=start_date,
                end_date=end_date,
                api_key=api_key
            )
            
            # Ejecutar caso de uso
            response = await use_case.execute(request)
            
            # Transformar respuesta
            if response.success:
                return {
                    'success': True,
                    'message': response.message,
                    'source': data_source.get_source_name(),
                    'data': self.transformer.stock_data_to_dict(response.data)
                }
            else:
                return {
                    'success': False,
                    'message': response.message,
                    'source': data_source.get_source_name(),
                    'data': []
                }
                
        except Exception as e:
            logger.error(f"Error en controlador: {str(e)}")
            return {
                'success': False,
                'message': f"Error interno: {str(e)}",
                'data': []
            }
    
    async def compare_all_sources(
        self,
        symbol: str,
        start_date_str: str,
        end_date_str: str,
        api_keys: Dict[str, str] = None
    ) -> Dict[str, Any]:
        '''Comparar todas las fuentes de datos disponibles'''
        
        try:
            # Parsear fechas
            start_date = datetime.strptime(start_date_str, '%Y-%m-%d').date()
            end_date = datetime.strptime(end_date_str, '%Y-%m-%d').date()
            
            # Crear todas las fuentes disponibles
            sources = []
            for source_type in DataSourceFactory.get_available_sources():
                source = DataSourceFactory.create(source_type)
                sources.append(source)
            
            # Crear request
            request = CompareSourcesRequest(
                symbol=symbol,
                start_date=start_date,
                end_date=end_date,
                sources=sources,
                api_keys=api_keys or {}
            )
            
            # Ejecutar comparación
            comparison_response = await self.compare_use_case.execute(request)
            
            # Transformar resultados
            results = {}
            for source_name, response in comparison_response.results.items():
                if response.success:
                    results[source_name] = {
                        'success': True,
                        'message': response.message,
                        'data': self.transformer.stock_data_to_dict(response.data)
                    }
                else:
                    results[source_name] = {
                        'success': False,
                        'message': response.message,
                        'data': []
                    }
            
            return {
                'success': True,
                'symbol': symbol,
                'results': results,
                'summary': {
                    'total_sources': len(sources),
                    'successful': comparison_response.successful_count,
                    'failed': comparison_response.failed_count
                }
            }
            
        except Exception as e:
            logger.error(f"Error comparando fuentes: {str(e)}")
            return {
                'success': False,
                'message': f"Error interno: {str(e)}"
            }
    
    def get_available_sources(self) -> Dict[str, Any]:
        '''Obtener información de fuentes disponibles'''
        try:
            return {
                'success': True,
                'sources': DataSourceFactory.get_all_sources_info()
            }
        except Exception as e:
            logger.error(f"Error obteniendo fuentes: {str(e)}")
            return {
                'success': False,
                'message': str(e)
            }