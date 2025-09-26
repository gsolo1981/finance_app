
from dataclasses import dataclass
from datetime import datetime, date
from typing import List, Optional, Dict
from decimal import Decimal

from .stock_data import StockData


@dataclass
class MarketIndex:
    '''Índice de mercado (S&P 500, NASDAQ, etc.)'''
    
    name: str
    symbol: str
    value: Decimal
    change: Decimal
    change_percent: Decimal
    date: date
    
    @property
    def is_positive(self) -> bool:
        '''Verdadero si el cambio es positivo'''
        return self.change > 0


@dataclass
class MarketSector:
    '''Sector del mercado'''
    
    name: str
    stocks: List[str]  # Lista de símbolos en el sector
    average_performance: Optional[Decimal] = None
    
    def add_stock(self, symbol: str):
        '''Agregar stock al sector'''
        if symbol not in self.stocks:
            self.stocks.append(symbol)


@dataclass
class MarketData:
    '''Datos generales del mercado'''
    
    date: date
    indices: List[MarketIndex]
    sectors: List[MarketSector]
    total_volume: int
    advancing_stocks: int
    declining_stocks: int
    unchanged_stocks: int
    retrieved_at: datetime
    
    @property
    def total_stocks(self) -> int:
        '''Total de stocks'''
        return self.advancing_stocks + self.declining_stocks + self.unchanged_stocks
    
    @property
    def advance_decline_ratio(self) -> Decimal:
        '''Ratio de stocks que suben vs bajan'''
        if self.declining_stocks == 0:
            return Decimal('inf')
        return Decimal(self.advancing_stocks) / Decimal(self.declining_stocks)
    
    @property
    def market_sentiment(self) -> str:
        '''Sentimiento del mercado basado en advance/decline ratio'''
        ratio = float(self.advance_decline_ratio)
        
        if ratio > 2.0:
            return "Muy Alcista"
        elif ratio > 1.5:
            return "Alcista"
        elif ratio > 0.8:
            return "Neutral"
        elif ratio > 0.5:
            return "Bajista"
        else:
            return "Muy Bajista"
    
    def get_index_by_symbol(self, symbol: str) -> Optional[MarketIndex]:
        '''Obtener índice por símbolo'''
        for index in self.indices:
            if index.symbol == symbol:
                return index
        return None
    
    def get_sector_by_name(self, name: str) -> Optional[MarketSector]:
        '''Obtener sector por nombre'''
        for sector in self.sectors:
            if sector.name.lower() == name.lower():
                return sector
        return None


@dataclass
class Portfolio:
    '''Portafolio de inversión'''
    
    name: str
    positions: Dict[str, Dict[str, any]]  # symbol -> {quantity, avg_price, etc}
    cash: Decimal
    created_at: datetime
    updated_at: datetime
    
    def add_position(self, symbol: str, quantity: int, price: Decimal):
        '''Agregar posición al portafolio'''
        if symbol in self.positions:
            # Promedio ponderado si ya existe
            current_qty = self.positions[symbol]['quantity']
            current_avg = self.positions[symbol]['avg_price']
            
            new_qty = current_qty + quantity
            new_avg = ((current_avg * current_qty) + (price * quantity)) / new_qty
            
            self.positions[symbol] = {
                'quantity': new_qty,
                'avg_price': new_avg,
                'last_price': price
            }
        else:
            self.positions[symbol] = {
                'quantity': quantity,
                'avg_price': price,
                'last_price': price
            }
        
        # Reducir cash
        self.cash -= price * quantity
        self.updated_at = datetime.now()
    
    def remove_position(self, symbol: str, quantity: int, price: Decimal):
        '''Remover posición del portafolio'''
        if symbol not in self.positions:
            raise ValueError(f"No existe posición para {symbol}")
        
        current_qty = self.positions[symbol]['quantity']
        if quantity > current_qty:
            raise ValueError(f"No hay suficiente cantidad de {symbol}")
        
        new_qty = current_qty - quantity
        if new_qty == 0:
            del self.positions[symbol]
        else:
            self.positions[symbol]['quantity'] = new_qty
            self.positions[symbol]['last_price'] = price
        
        # Aumentar cash
        self.cash += price * quantity
        self.updated_at = datetime.now()
    
    def get_total_value(self, current_prices: Dict[str, Decimal]) -> Decimal:
        '''Valor total del portafolio'''
        total = self.cash
        
        for symbol, position in self.positions.items():
            if symbol in current_prices:
                total += current_prices[symbol] * position['quantity']
        
        return total
    
    def get_unrealized_pnl(self, current_prices: Dict[str, Decimal]) -> Dict[str, Decimal]:
        '''P&L no realizado por posición'''
        pnl = {}
        
        for symbol, position in self.positions.items():
            if symbol in current_prices:
                current_value = current_prices[symbol] * position['quantity']
                cost_basis = position['avg_price'] * position['quantity']
                pnl[symbol] = current_value - cost_basis
        
        return pnl