"""

# -----------------------------------------------------------------------------
# tests/unit/test_entities.py - FALTABA COMPLETAMENTE
# -----------------------------------------------------------------------------
test_entities_content = """
'''
Tests para entidades
'''

import pytest
from datetime import date
from decimal import Decimal

from app.core.entities.stock_data import StockPrice, StockData


class TestStockPrice:
    '''Tests para StockPrice'''
    
    def test_create_stock_price(self):
        '''Test crear stock price'''
        price = StockPrice(
            date=date(2024, 1, 15),
            open=Decimal('45.50'),
            high=Decimal('46.20'),
            low=Decimal('45.10'),
            close=Decimal('45.80'),
            volume=1000000
        )
        
        assert price.date == date(2024, 1, 15)
        assert price.open == Decimal('45.50')
        assert price.close == Decimal('45.80')
        assert price.volume == 1000000
    
    def test_is_bullish(self):
        '''Test si el día es alcista'''
        bullish_price = StockPrice(
            date=date(2024, 1, 15),
            open=Decimal('45.00'),
            high=Decimal('46.00'),
            low=Decimal('44.50'),
            close=Decimal('45.50'),  # Mayor que open
            volume=1000000
        )
        
        bearish_price = StockPrice(
            date=date(2024, 1, 15),
            open=Decimal('45.50'),
            high=Decimal('46.00'),
            low=Decimal('44.50'),
            close=Decimal('45.00'),  # Menor que open
            volume=1000000
        )
        
        assert bullish_price.is_bullish == True
        assert bearish_price.is_bullish == False
    
    def test_price_change(self):
        '''Test cambio de precio'''
        price = StockPrice(
            date=date(2024, 1, 15),
            open=Decimal('45.00'),
            high=Decimal('46.00'),
            low=Decimal('44.50'),
            close=Decimal('45.50'),
            volume=1000000
        )
        
        assert price.price_change == Decimal('0.50')
        assert abs(price.price_change_percent - Decimal('1.11')) < Decimal('0.01')
    
    def test_invalid_price_high_low(self):
        '''Test validación high < low'''
        with pytest.raises(ValueError):
            StockPrice(
                date=date(2024, 1, 15),
                open=Decimal('45.00'),
                high=Decimal('44.00'),  # Menor que low
                low=Decimal('45.00'),
                close=Decimal('45.50'),
                volume=1000000
            )
    
    def test_invalid_volume(self):
        '''Test validación volumen negativo'''
        with pytest.raises(ValueError):
            StockPrice(
                date=date(2024, 1, 15),
                open=Decimal('45.00'),
                high=Decimal('46.00'),
                low=Decimal('44.00'),
                close=Decimal('45.50'),
                volume=-1000  # Negativo
            )


class TestStockData:
    '''Tests para StockData'''
    
    def test_create_stock_data(self, sample_stock_data):
        '''Test crear stock data'''
        assert sample_stock_data.symbol == 'TEST'
        assert len(sample_stock_data.prices) == 10
        assert sample_stock_data.source == 'test_source'
    
    def test_latest_price(self, sample_stock_data):
        '''Test precio más reciente'''
        latest = sample_stock_data.latest_price
        assert latest.date == date(2024, 1, 24)  # Último día
    
    def test_earliest_price(self, sample_stock_data):
        '''Test precio más antiguo'''
        earliest = sample_stock_data.earliest_price
        assert earliest.date == date(2024, 1, 15)  # Primer día
    
    def test_total_return(self, sample_stock_data):
        '''Test retorno total'''
        total_return = sample_stock_data.total_return
        assert total_return > 0  # Debería ser positivo con datos de prueba
    
    def test_average_price(self, sample_stock_data):
        '''Test precio promedio'''
        avg_price = sample_stock_data.average_price
        assert avg_price > 0
        assert isinstance(avg_price, Decimal)
    
    def test_get_price_by_date(self, sample_stock_data):
        '''Test obtener precio por fecha'''
        target_date = date(2024, 1, 20)
        price = sample_stock_data.get_price_by_date(target_date)
        
        assert price is not None
        assert price.date == target_date
    
    def test_get_prices_in_range(self, sample_stock_data):
        '''Test obtener precios en rango'''
        start_date = date(2024, 1, 18)
        end_date = date(2024, 1, 22)
        
        prices_in_range = sample_stock_data.get_prices_in_range(start_date, end_date)
        
        assert len(prices_in_range) == 5  # 5 días en el rango
        assert all(start_date <= p.date <= end_date for p in prices_in_range)
    
    def test_empty_symbol_validation(self):
        '''Test validación símbolo vacío'''
        with pytest.raises(ValueError):
            StockData(
                symbol='',  # Vacío
                prices=[],
                source='test',
                retrieved_at=datetime.now()
            )
    
    def test_empty_prices_validation(self):
        '''Test validación precios vacíos'''
        with pytest.raises(ValueError):
            StockData(
                symbol='TEST',
                prices=[],  # Vacío
                source='test',
                retrieved_at=datetime.now()
            )