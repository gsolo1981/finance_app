"""

# -----------------------------------------------------------------------------
# tests/unit/test_use_cases.py - FALTABA COMPLETAMENTE
# -----------------------------------------------------------------------------
test_use_cases_content = """
'''
Tests para casos de uso
'''

import pytest
from datetime import date
from unittest.mock import Mock, AsyncMock

from app.core.use_cases.get_stock_data import GetStockDataUseCase, GetStockDataRequest
from app.core.use_cases.analyze_stock import AnalyzeStockUseCase
from app.core.interfaces.data_source_interface import DataSourceError


class TestGetStockDataUseCase:
    '''Tests para GetStockDataUseCase'''
    
    @pytest.mark.asyncio
    async def test_successful_execution(self, sample_stock_data):
        '''Test ejecución exitosa'''
        # Mock data source
        mock_source = Mock()
        mock_source.get_stock_data = AsyncMock(return_value=sample_stock_data)
        
        # Use case
        use_case = GetStockDataUseCase(mock_source)
        
        # Request
        request = GetStockDataRequest(
            symbol='TEST',
            start_date=date(2024, 1, 1),
            end_date=date(2024, 1, 31)
        )
        
        # Execute
        response = await use_case.execute(request)
        
        # Assertions
        assert response.success == True
        assert response.data == sample_stock_data
        assert 'exitosamente' in response.message
    
    @pytest.mark.asyncio
    async def test_data_source_error(self):
        '''Test error en fuente de datos'''
        # Mock data source que falla
        mock_source = Mock()
        mock_source.get_stock_data = AsyncMock(
            side_effect=DataSourceError("Connection failed")
        )
        
        # Use case
        use_case = GetStockDataUseCase(mock_source)
        
        # Request
        request = GetStockDataRequest(
            symbol='TEST',
            start_date=date(2024, 1, 1),
            end_date=date(2024, 1, 31)
        )
        
        # Execute
        response = await use_case.execute(request)
        
        # Assertions
        assert response.success == False
        assert response.data is None
        assert 'Connection failed' in response.message
    
    def test_invalid_request_empty_symbol(self):
        '''Test request inválido - símbolo vacío'''
        with pytest.raises(ValueError):
            GetStockDataRequest(
                symbol='',  # Vacío
                start_date=date(2024, 1, 1),
                end_date=date(2024, 1, 31)
            )
    
    def test_invalid_request_dates(self):
        '''Test request inválido - fechas incorrectas'''
        with pytest.raises(ValueError):
            GetStockDataRequest(
                symbol='TEST',
                start_date=date(2024, 1, 31),  # Después de end_date
                end_date=date(2024, 1, 1)
            )


class TestAnalyzeStockUseCase:
    '''Tests para AnalyzeStockUseCase'''
    
    def test_successful_analysis(self, sample_stock_data):
        '''Test análisis exitoso'''
        use_case = AnalyzeStockUseCase()
        
        result = use_case.execute(sample_stock_data)
        
        assert result.stock_data == sample_stock_data
        assert result.total_days == 10
        assert result.latest_price > 0
        assert result.volatility >= 0
        assert result.bullish_days + result.bearish_days == result.total_days
    
    def test_analysis_metrics(self, sample_stock_data):
        '''Test métricas específicas del análisis'''
        use_case = AnalyzeStockUseCase()
        
        result = use_case.execute(sample_stock_data)
        
        # Verificar que las métricas están calculadas
        assert isinstance(result.average_price, float)
        assert isinstance(result.volatility, float)
        assert isinstance(result.total_return, float)
        assert isinstance(result.bullish_percentage, float)
        
        # Verificar rangos válidos
        assert 0 <= result.bullish_percentage <= 100
        assert result.max_price >= result.min_price
        assert result.max_price >= result.latest_price >= result.min_price
    
    def test_empty_data_error(self):
        '''Test error con datos vacíos'''
        use_case = AnalyzeStockUseCase()
        
        empty_stock_data = StockData(
            symbol='TEST',
            prices=[],
            source='test',
            retrieved_at=datetime.now()
        )
        
        with pytest.raises(ValueError):
            use_case.execute(empty_stock_data)