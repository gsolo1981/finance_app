"""

# -----------------------------------------------------------------------------
# app/core/use_cases/compare_sources.py - NUEVO CASO DE USO
# -----------------------------------------------------------------------------
"""
'''
Caso de uso: Comparar múltiples fuentes de datos
'''

import logging
import asyncio
from datetime import date
from typing import List, Dict, Optional

from app.core.interfaces.data_source_interface import DataSourceInterface
from app.core.entities.stock_data import StockData
from app.core.use_cases.get_stock_data import GetStockDataRequest, GetStockDataResponse


logger = logging.getLogger(__name__)


class CompareSourcesRequest:
    '''Request para comparar múltiples fuentes'''
    
    def __init__(
        self,
        symbol: str,
        start_date: date,
        end_date: date,
        sources: List[DataSourceInterface],
        api_keys: Optional[Dict[str, str]] = None
    ):
        self.symbol = symbol
        self.start_date = start_date
        self.end_date = end_date
        self.sources = sources
        self.api_keys = api_keys or {}


class CompareSourcesResponse:
    '''Response de comparación de fuentes'''
    
    def __init__(
        self,
        symbol: str,
        results: Dict[str, GetStockDataResponse],
        successful_count: int,
        failed_count: int
    ):
        self.symbol = symbol
        self.results = results
        self.successful_count = successful_count
        self.failed_count = failed_count


class CompareSourcesUseCase:
    '''Caso de uso para comparar múltiples fuentes de datos'''
    
    async def execute(self, request: CompareSourcesRequest) -> CompareSourcesResponse:
        '''Ejecutar comparación de fuentes'''
        
        logger.info(f"Comparando {len(request.sources)} fuentes para {request.symbol}")
        
        # Crear tasks para obtener datos de todas las fuentes en paralelo
        tasks = []
        source_names = []
        
        for source in request.sources:
            source_name = source.get_source_name()
            api_key = request.api_keys.get(source_name.lower().replace(' ', '_'))
            
            task = self._get_data_from_source(
                source=source,
                symbol=request.symbol,
                start_date=request.start_date,
                end_date=request.end_date,
                api_key=api_key
            )
            
            tasks.append(task)
            source_names.append(source_name)
        
        # Ejecutar todas las tasks en paralelo
        results_list = await asyncio.gather(*tasks, return_exceptions=True)
        
        # Procesar resultados
        results = {}
        successful_count = 0
        failed_count = 0
        
        for source_name, result in zip(source_names, results_list):
            if isinstance(result, Exception):
                results[source_name] = GetStockDataResponse(
                    success=False,
                    message=str(result)
                )
                failed_count += 1
            else:
                results[source_name] = result
                if result.success:
                    successful_count += 1
                else:
                    failed_count += 1
        
        return CompareSourcesResponse(
            symbol=request.symbol,
            results=results,
            successful_count=successful_count,
            failed_count=failed_count
        )
    
    async def _get_data_from_source(
        self,
        source: DataSourceInterface,
        symbol: str,
        start_date: date,
        end_date: date,
        api_key: Optional[str]
    ) -> GetStockDataResponse:
        '''Obtener datos de una fuente específica'''
        
        try:
            stock_data = await source.get_stock_data(
                symbol=symbol,
                start_date=start_date,
                end_date=end_date,
                api_key=api_key
            )
            
            message = f"Datos obtenidos exitosamente: {len(stock_data.prices)} registros"
            
            return GetStockDataResponse(
                success=True,
                data=stock_data,
                message=message
            )
            
        except Exception as e:
            logger.error(f"Error en {source.get_source_name()}: {str(e)}")
            return GetStockDataResponse(
                success=False,
                message=str(e)
            )