
import logging
from datetime import datetime, date

from app.core.interfaces.data_source_interface import DataSourceInterface
from app.core.interfaces.repository_interface import RepositoryInterface
from app.core.entities.stock_data import StockData
from app.core.use_cases.get_stock_data import GetStockDataRequest, GetStockDataResponse


logger = logging.getLogger(__name__)


class CachedGetStockDataUseCase:
    '''Caso de uso que usa cache para obtener datos'''
    
    def __init__(
        self, 
        data_source: DataSourceInterface,
        repository: RepositoryInterface,
        cache_duration_hours: int = 24
    ):
        self.data_source = data_source
        self.repository = repository
        self.cache_duration_hours = cache_duration_hours
    
    async def execute(self, request: GetStockDataRequest) -> GetStockDataResponse:
        '''Ejecutar con cache'''
        
        try:
            logger.info(f"Buscando datos en cache para {request.symbol}")
            
            # Intentar obtener de cache primero
            cached_data = await self.repository.get_stock_data(
                request.symbol,
                request.start_date,
                request.end_date
            )
            
            if cached_data and self._is_cache_valid(cached_data):
                logger.info(f"Datos encontrados en cache para {request.symbol}")
                return GetStockDataResponse(
                    success=True,
                    data=cached_data,
                    message=f"Datos obtenidos del cache: {len(cached_data.prices)} registros"
                )
            
            # Si no hay cache válido, obtener de fuente original
            logger.info(f"Obteniendo datos frescos para {request.symbol}")
            stock_data = await self.data_source.get_stock_data(
                symbol=request.symbol,
                start_date=request.start_date,
                end_date=request.end_date,
                api_key=request.api_key
            )
            
            # Guardar en cache
            await self.repository.save_stock_data(stock_data)
            
            return GetStockDataResponse(
                success=True,
                data=stock_data,
                message=f"Datos obtenidos y guardados en cache: {len(stock_data.prices)} registros"
            )
            
        except Exception as e:
            logger.error(f"Error en cache use case: {str(e)}")
            return GetStockDataResponse(
                success=False,
                message=str(e)
            )
    
    def _is_cache_valid(self, stock_data: StockData) -> bool:
        '''Verificar si el cache es válido'''
        
        cache_age = datetime.now() - stock_data.retrieved_at
        max_age_hours = self.cache_duration_hours
        
        return cache_age.total_seconds() < (max_age_hours * 3600)