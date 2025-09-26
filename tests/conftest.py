conftest_content = """
'''
Configuración de tests
'''

import pytest
import asyncio
from datetime import date, datetime
from decimal import Decimal

from app.core.entities.stock_data import StockData, StockPrice
from app.infrastructure.data_sources.yfinance_source import YFinanceSource
from app.infrastructure.repositories.stock_repository import InMemoryStockRepository


@pytest.fixture(scope="session")
def event_loop():
    '''Event loop para tests async'''
    loop = asyncio.get_event_loop_policy().new_event_loop()
    yield loop
    loop.close()


@pytest.fixture
def sample_stock_price():
    '''Stock price de ejemplo'''
    return StockPrice(
        date=date(2024, 1, 15),
        open=Decimal('45.50'),
        high=Decimal('46.20'),
        low=Decimal('45.10'),
        close=Decimal('45.80'),
        volume=1000000
    )


@pytest.fixture
def sample_stock_data(sample_stock_price):
    '''Stock data de ejemplo'''
    prices = [sample_stock_price]
    
    # Agregar más precios para testing
    for i in range(1, 10):
        price = StockPrice(
            date=date(2024, 1, 15 + i),
            open=Decimal('45.50') + Decimal(str(i * 0.1)),
            high=Decimal('46.20') + Decimal(str(i * 0.1)),
            low=Decimal('45.10') + Decimal(str(i * 0.1)),
            close=Decimal('45.80') + Decimal(str(i * 0.1)),
            volume=1000000 + (i * 10000)
        )
        prices.append(price)
    
    return StockData(
        symbol='TEST',
        prices=prices,
        source='test_source',
        retrieved_at=datetime.now()
    )


@pytest.fixture
def memory_repository():
    '''Repositorio en memoria para tests'''
    return InMemoryStockRepository()


@pytest.fixture
def yfinance_source():
    '''Fuente yfinance para tests'''
    return YFinanceSource()