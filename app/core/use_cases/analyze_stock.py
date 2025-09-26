
import logging
from typing import Dict, Any, List
from decimal import Decimal
from datetime import date, timedelta

from app.core.entities.stock_data import StockData, StockPrice


logger = logging.getLogger(__name__)


class StockAnalysisResult:
    '''Resultado del análisis de stock'''
    
    def __init__(self, stock_data: StockData):
        self.stock_data = stock_data
        self._calculate_metrics()
    
    def _calculate_metrics(self):
        '''Calcular todas las métricas de análisis'''
        prices = [price.close for price in self.stock_data.prices]
        volumes = [price.volume for price in self.stock_data.prices]
        
        # Métricas básicas
        self.total_days = len(prices)
        self.latest_price = float(prices[-1])
        self.first_price = float(prices[0])
        self.average_price = float(sum(prices) / len(prices))
        self.max_price = float(max(prices))
        self.min_price = float(min(prices))
        
        # Retorno total
        self.total_return = ((self.latest_price - self.first_price) / self.first_price) * 100
        
        # Volatilidad (desviación estándar)
        mean = self.average_price
        variance = sum((float(p) - mean) ** 2 for p in prices) / len(prices)
        self.volatility = variance ** 0.5
        
        # Volumen
        self.average_volume = sum(volumes) / len(volumes)
        self.total_volume = sum(volumes)
        
        # Días alcistas vs bajistas
        bullish_days = sum(1 for price in self.stock_data.prices if price.is_bullish)
        self.bullish_days = bullish_days
        self.bearish_days = self.total_days - bullish_days
        self.bullish_percentage = (bullish_days / self.total_days) * 100
        
        # Mejor y peor día
        daily_changes = []
        for price in self.stock_data.prices:
            change_percent = float(price.price_change_percent)
            daily_changes.append((price.date, change_percent, price))
        
        self.best_day = max(daily_changes, key=lambda x: x[1])
        self.worst_day = min(daily_changes, key=lambda x: x[1])
        
        # Racha más larga
        self.longest_bull_streak = self._calculate_longest_streak(True)
        self.longest_bear_streak = self._calculate_longest_streak(False)
    
    def _calculate_longest_streak(self, bullish: bool) -> int:
        '''Calcular la racha más larga de días alcistas/bajistas'''
        max_streak = 0
        current_streak = 0
        
        for price in self.stock_data.prices:
            if price.is_bullish == bullish:
                current_streak += 1
                max_streak = max(max_streak, current_streak)
            else:
                current_streak = 0
        
        return max_streak


class AnalyzeStockUseCase:
    '''Caso de uso para análisis avanzado de stock'''
    
    def execute(self, stock_data: StockData) -> StockAnalysisResult:
        '''Ejecutar análisis completo'''
        
        logger.info(f"Analizando datos de {stock_data.symbol}")
        
        if not stock_data.prices:
            raise ValueError("No hay datos para analizar")
        
        analysis = StockAnalysisResult(stock_data)
        
        logger.info(f"Análisis completado para {stock_data.symbol}: {len(stock_data.prices)} días")
        
        return analysis


class CompareAnalysisResult:
    '''Resultado de comparación entre fuentes'''
    
    def __init__(self, analyses: Dict[str, StockAnalysisResult]):
        self.analyses = analyses
        self.symbol = next(iter(analyses.values())).stock_data.symbol
        self._calculate_comparison_metrics()
    
    def _calculate_comparison_metrics(self):
        '''Calcular métricas de comparación'''
        
        # Precio promedio por fuente
        self.average_prices = {
            source: analysis.average_price
            for source, analysis in self.analyses.items()
        }
        
        # Diferencias en precio final
        latest_prices = {
            source: analysis.latest_price
            for source, analysis in self.analyses.items()
        }
        
        if len(latest_prices) > 1:
            prices_list = list(latest_prices.values())
            self.price_variance = max(prices_list) - min(prices_list)
            self.price_variance_percent = (self.price_variance / min(prices_list)) * 100
        else:
            self.price_variance = 0
            self.price_variance_percent = 0
        
        # Fuente más confiable (menos volátil)
        volatilities = {
            source: analysis.volatility
            for source, analysis in self.analyses.items()
        }
        
        if volatilities:
            self.most_stable_source = min(volatilities, key=volatilities.get)
            self.least_stable_source = max(volatilities, key=volatilities.get)
        
        # Consenso de datos
        self.data_consensus = len([a for a in self.analyses.values() if len(a.stock_data.prices) > 0])
        self.total_sources = len(self.analyses)


class CompareSourcesAnalysisUseCase:
    '''Caso de uso para comparar análisis de múltiples fuentes'''
    
    def __init__(self):
        self.analyze_use_case = AnalyzeStockUseCase()
    
    def execute(self, stock_data_by_source: Dict[str, StockData]) -> CompareAnalysisResult:
        '''Comparar análisis de múltiples fuentes'''
        
        logger.info(f"Comparando análisis de {len(stock_data_by_source)} fuentes")
        
        analyses = {}
        for source, stock_data in stock_data_by_source.items():
            if stock_data and stock_data.prices:
                analyses[source] = self.analyze_use_case.execute(stock_data)
        
        comparison = CompareAnalysisResult(analyses)
        
        logger.info(f"Comparación completada: {len(analyses)} análisis válidos")
        
        return comparison