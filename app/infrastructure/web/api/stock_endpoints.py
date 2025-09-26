"""

# -----------------------------------------------------------------------------
# app/infrastructure/web/api/stock_endpoints.py
# -----------------------------------------------------------------------------
"""
'''
Endpoints de API para stock
'''
import asyncio
from flask import Blueprint, request, jsonify
from app.adapters.stock_controller import StockController
from app.core.use_cases.analyze_stock import AnalyzeStockUseCase, CompareSourcesAnalysisUseCase
from app.adapters.data_transformer import StockDataTransformer


# Crear blueprint
stock_bp = Blueprint('stock', __name__)

# Crear instancias
controller = StockController()
analyze_use_case = AnalyzeStockUseCase()
compare_analysis_use_case = CompareSourcesAnalysisUseCase()
transformer = StockDataTransformer()


def async_route(f):
    '''Decorator para rutas async en Flask'''
    def wrapper(*args, **kwargs):
        loop = asyncio.new_event_loop()
        asyncio.set_event_loop(loop)
        try:
            return loop.run_until_complete(f(*args, **kwargs))
        finally:
            loop.close()
    wrapper.__name__ = f.__name__
    return wrapper


@stock_bp.route('/intc')
@async_route
async def get_intc_data():
    '''Endpoint legacy para INTC (compatibilidad)'''
    
    start_date = request.args.get('start_date')
    end_date = request.args.get('end_date')
    source = request.args.get('source', 'yfinance')
    api_key = request.args.get('api_key')
    
    if not start_date or not end_date:
        return jsonify({
            'success': False,
            'message': 'start_date y end_date son requeridos',
            'data': []
        }), 400
    
    result = await controller.get_stock_data('INTC', start_date, end_date, source, api_key)
    status_code = 200 if result['success'] else 500
    return jsonify(result), status_code


@stock_bp.route('/stock/<symbol>')
@async_route
async def get_stock_data(symbol):
    '''Endpoint para obtener datos de cualquier símbolo'''
    
    start_date = request.args.get('start_date')
    end_date = request.args.get('end_date')
    source = request.args.get('source', 'yfinance')
    api_key = request.args.get('api_key')
    
    if not start_date or not end_date:
        return jsonify({
            'success': False,
            'message': 'start_date y end_date son requeridos',
            'data': []
        }), 400
    
    result = await controller.get_stock_data(symbol, start_date, end_date, source, api_key)
    status_code = 200 if result['success'] else 500
    return jsonify(result), status_code


@stock_bp.route('/analyze/<symbol>')
@async_route
async def analyze_stock(symbol):
    '''Endpoint para análisis avanzado de un símbolo'''
    
    start_date = request.args.get('start_date')
    end_date = request.args.get('end_date')
    source = request.args.get('source', 'yfinance')
    api_key = request.args.get('api_key')
    
    if not start_date or not end_date:
        return jsonify({
            'success': False,
            'message': 'start_date y end_date son requeridos'
        }), 400
    
    try:
        # Obtener datos
        stock_result = await controller.get_stock_data(symbol, start_date, end_date, source, api_key)
        
        if not stock_result['success']:
            return jsonify(stock_result), 500
        
        # Convertir a StockData (necesario crear método en controller)
        # TODO: Implementar método para convertir de dict a StockData
        
        return jsonify({
            'success': True,
            'message': 'Análisis completado',
            'data': stock_result['data'],  # Por ahora retornar datos originales
            'analysis': {}  # TODO: Agregar análisis real
        })
        
    except Exception as e:
        return jsonify({
            'success': False,
            'message': f'Error en análisis: {str(e)}'
        }), 500


@stock_bp.route('/compare/<symbol>')
@async_route
async def compare_sources(symbol):
    '''Endpoint para comparar todas las fuentes'''
    
    start_date = request.args.get('start_date')
    end_date = request.args.get('end_date')
    
    # API keys opcionales
    api_keys = {
        'alpha_vantage': request.args.get('alpha_vantage_key'),
        'fmp': request.args.get('fmp_key'),
        'quandl': request.args.get('quandl_key')
    }
    
    if not start_date or not end_date:
        return jsonify({
            'success': False,
            'message': 'start_date y end_date son requeridos'
        }), 400
    
    result = await controller.compare_all_sources(symbol, start_date, end_date, api_keys)
    status_code = 200 if result['success'] else 500
    return jsonify(result), status_code


@stock_bp.route('/sources')
def get_sources():
    '''Endpoint para obtener fuentes disponibles'''
    return jsonify(controller.get_available_sources())


@stock_bp.route('/analyze/<symbol>')
@async_route
async def analyze_stock_complete(symbol):
    '''Endpoint completo para análisis'''
    
    start_date = request.args.get('start_date')
    end_date = request.args.get('end_date')
    source = request.args.get('source', 'yfinance')
    
    if not start_date or not end_date:
        return jsonify({'success': False, 'message': 'Fechas requeridas'}), 400
    
    try:
        # Obtener datos usando el controlador
        stock_result = await controller.get_stock_data(symbol, start_date, end_date, source)
        
        if not stock_result['success']:
            return jsonify(stock_result), 500
        
        # Convertir datos a entidad StockData para análisis
        from app.adapters.data_transformer import StockDataTransformer
        from app.core.use_cases.analyze_stock import AnalyzeStockUseCase
        from datetime import datetime
        
        # Crear StockData desde la respuesta
        prices = []
        for price_dict in stock_result['data']:
            from app.core.entities.stock_data import StockPrice
            from decimal import Decimal
            
            price = StockPrice(
                date=datetime.strptime(price_dict['date'], '%Y-%m-%d').date(),
                open=Decimal(str(price_dict['open'])),
                high=Decimal(str(price_dict['high'])),
                low=Decimal(str(price_dict['low'])),
                close=Decimal(str(price_dict['close'])),
                volume=price_dict['volume']
            )
            prices.append(price)
        
        from app.core.entities.stock_data import StockData
        stock_data = StockData(
            symbol=symbol,
            prices=prices,
            source=stock_result['source'],
            retrieved_at=datetime.now()
        )
        
        # Ejecutar análisis
        analyze_use_case = AnalyzeStockUseCase()
        analysis = analyze_use_case.execute(stock_data)
        
        # Transformar resultado
        transformer = StockDataTransformer()
        
        return jsonify({
            'success': True,
            'symbol': symbol,
            'source': stock_result['source'],
            'data': stock_result['data'],
            'analysis': transformer.analysis_to_dict(analysis)
        })
        
    except Exception as e:
        logger.error(f"Error en análisis: {str(e)}")
        return jsonify({
            'success': False,
            'message': f'Error en análisis: {str(e)}'
        }), 500