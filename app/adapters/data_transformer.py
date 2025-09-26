"""

# -----------------------------------------------------------------------------
# app/adapters/data_transformer.py
# -----------------------------------------------------------------------------
"""
'''
Transformador de datos entre capas
'''


from typing import Dict, Any, List
from app.core.entities.stock_data import StockData, StockPrice
from app.core.use_cases.analyze_stock import StockAnalysisResult, CompareAnalysisResult


class StockDataTransformer:
    '''Transforma datos de entidades a formatos de API'''
    
    def stock_price_to_dict(self, price: StockPrice) -> Dict[str, Any]:
        '''Convertir StockPrice a diccionario'''
        return {
            'date': price.date.isoformat(),
            'open': float(price.open),
            'high': float(price.high),
            'low': float(price.low),
            'close': float(price.close),
            'volume': price.volume,
            'is_bullish': price.is_bullish,
            'price_change': float(price.price_change),
            'price_change_percent': float(price.price_change_percent)
        }
    
    def stock_data_to_dict(self, stock_data: StockData) -> List[Dict[str, Any]]:
        '''Convertir StockData a lista de diccionarios'''
        return [
            self.stock_price_to_dict(price)
            for price in stock_data.prices
        ]
    
    def analysis_to_dict(self, analysis: StockAnalysisResult) -> Dict[str, Any]:
        '''Convertir análisis a diccionario'''
        return {
            'symbol': analysis.stock_data.symbol,
            'source': analysis.stock_data.source,
            'period': {
                'start': analysis.stock_data.earliest_price.date.isoformat(),
                'end': analysis.stock_data.latest_price.date.isoformat(),
                'total_days': analysis.total_days
            },
            'price_metrics': {
                'latest_price': analysis.latest_price,
                'first_price': analysis.first_price,
                'average_price': round(analysis.average_price, 2),
                'max_price': analysis.max_price,
                'min_price': analysis.min_price,
                'total_return_percent': round(analysis.total_return, 2),
                'volatility': round(analysis.volatility, 2)
            },
            'volume_metrics': {
                'average_volume': int(analysis.average_volume),
                'total_volume': analysis.total_volume
            },
            'trend_analysis': {
                'bullish_days': analysis.bullish_days,
                'bearish_days': analysis.bearish_days,
                'bullish_percentage': round(analysis.bullish_percentage, 1),
                'longest_bull_streak': analysis.longest_bull_streak,
                'longest_bear_streak': analysis.longest_bear_streak
            },
            'extreme_days': {
                'best_day': {
                    'date': analysis.best_day[0].isoformat(),
                    'change_percent': round(analysis.best_day[1], 2),
                    'price': float(analysis.best_day[2].close)
                },
                'worst_day': {
                    'date': analysis.worst_day[0].isoformat(),
                    'change_percent': round(analysis.worst_day[1], 2),
                    'price': float(analysis.worst_day[2].close)
                }
            }
        }
    
    def comparison_to_dict(self, comparison: CompareAnalysisResult) -> Dict[str, Any]:
        '''Convertir comparación a diccionario'''
        return {
            'symbol': comparison.symbol,
            'total_sources': comparison.total_sources,
            'successful_sources': comparison.data_consensus,
            'price_comparison': {
                'average_prices': {
                    source: round(price, 2)
                    for source, price in comparison.average_prices.items()
                },
                'price_variance': round(comparison.price_variance, 2),
                'price_variance_percent': round(comparison.price_variance_percent, 2)
            },
            'reliability': {
                'most_stable_source': comparison.most_stable_source,
                'least_stable_source': comparison.least_stable_source
            },
            'individual_analyses': {
                source: self.analysis_to_dict(analysis)
                for source, analysis in comparison.analyses.items()
            }
        }