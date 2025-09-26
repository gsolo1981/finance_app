
from dataclasses import dataclass
from datetime import datetime, date
from typing import Optional, List
from decimal import Decimal


@dataclass
class StockPrice:
    '''Precio de una acción en un momento específico'''
    
    date: date
    open: Decimal
    high: Decimal
    low: Decimal
    close: Decimal
    volume: int
    adjusted_close: Optional[Decimal] = None
    
    def __post_init__(self):
        '''Validaciones después de la inicialización'''
        if self.high < self.low:
            raise ValueError("El precio máximo no puede ser menor al mínimo")
        if self.volume < 0:
            raise ValueError("El volumen no puede ser negativo")
    
    @property
    def is_bullish(self) -> bool:
        '''Verdadero si el precio de cierre es mayor al de apertura'''
        return self.close > self.open
    
    @property
    def price_change(self) -> Decimal:
        '''Cambio absoluto en el precio'''
        return self.close - self.open
    
    @property
    def price_change_percent(self) -> Decimal:
        '''Cambio porcentual en el precio'''
        if self.open == 0:
            return Decimal('0')
        return (self.price_change / self.open) * 100


@dataclass
class StockData:
    '''Datos históricos de una acción'''
    
    symbol: str
    prices: List[StockPrice]
    source: str
    retrieved_at: datetime
    
    def __post_init__(self):
        '''Validaciones después de la inicialización'''
        if not self.symbol:
            raise ValueError("El símbolo no puede estar vacío")
        if not self.prices:
            raise ValueError("Debe haber al menos un precio")
    
    @property
    def latest_price(self) -> StockPrice:
        '''Precio más reciente'''
        return max(self.prices, key=lambda p: p.date)
    
    @property
    def earliest_price(self) -> StockPrice:
        '''Precio más antiguo'''
        return min(self.prices, key=lambda p: p.date)
    
    @property
    def total_return(self) -> Decimal:
        '''Retorno total del período'''
        if len(self.prices) < 2:
            return Decimal('0')
        
        first_price = self.earliest_price.close
        last_price = self.latest_price.close
        
        if first_price == 0:
            return Decimal('0')
            
        return ((last_price - first_price) / first_price) * 100
    
    @property
    def average_price(self) -> Decimal:
        '''Precio promedio del período'''
        if not self.prices:
            return Decimal('0')
        
        total = sum(price.close for price in self.prices)
        return total / len(self.prices)
    
    def get_price_by_date(self, target_date: date) -> Optional[StockPrice]:
        '''Obtener precio por fecha específica'''
        for price in self.prices:
            if price.date == target_date:
                return price
        return None
    
    def get_prices_in_range(self, start_date: date, end_date: date) -> List[StockPrice]:
        '''Obtener precios en un rango de fechas'''
        return [
            price for price in self.prices
            if start_date <= price.date <= end_date
        ]