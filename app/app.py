'''
Factory de la aplicación Flask con arquitectura limpia
'''

from flask import Flask
from flask_cors import CORS
import os

def create_app():
    '''Factory para crear la aplicación Flask'''
    
    # Obtener el directorio base correcto (donde está run.py)
    base_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    
    # Configurar rutas absolutas correctas
    template_dir = os.path.join(base_dir, 'app', 'infrastructure', 'web', 'templates')
    static_dir = os.path.join(base_dir, 'app', 'infrastructure', 'web', 'static')
    
    print(f"🔍 Debug - Base directory: {base_dir}")
    print(f"🔍 Debug - Templates path: {template_dir}")
    print(f"🔍 Debug - Static path: {static_dir}")
    print(f"🔍 Debug - Templates exists: {os.path.exists(template_dir)}")
    
    if os.path.exists(template_dir):
        print(f"🔍 Debug - Files in templates: {os.listdir(template_dir)}")
    
    # Crear aplicación Flask con rutas específicas
    app = Flask(__name__, 
                template_folder=template_dir,
                static_folder=static_dir)
    
    # Configurar CORS
    CORS(app)
    
    # Registrar blueprints (rutas)
    register_blueprints(app)
    
    return app

def register_blueprints(app):
    '''Registrar todas las rutas de la aplicación'''
    
    # Ruta principal (frontend)
    @app.route('/')
    def index():
        from flask import render_template
        return render_template('index.html')
    
    @app.route('/api/health')
    def health():
        return {'status': 'OK', 'message': 'Aplicación funcionando'}
    
    @app.route('/api/intc')
    def get_intc():
        from flask import request, jsonify
        import yfinance as yf
        
        try:
            start_date = request.args.get('start_date')
            end_date = request.args.get('end_date')
            
            if not start_date or not end_date:
                return jsonify({'success': False, 'message': 'Fechas requeridas'})
            
            ticker = yf.Ticker("INTC")
            data = ticker.history(start=start_date, end=end_date)
            
            if data.empty:
                return jsonify({'success': False, 'message': 'No se encontraron datos'})
            
            result = []
            for date, row in data.iterrows():
                result.append({
                    'date': date.strftime('%Y-%m-%d'),
                    'open': round(float(row['Open']), 2),
                    'high': round(float(row['High']), 2),
                    'low': round(float(row['Low']), 2),
                    'close': round(float(row['Close']), 2),
                    'volume': int(row['Volume'])
                })
            
            return jsonify({
                'success': True,
                'message': f'Datos obtenidos: {len(result)} registros',
                'data': result
            })
            
        except Exception as e:
            return jsonify({'success': False, 'message': f'Error: {str(e)}'})
        
    @app.route('/api/sources')
    def get_sources():
        return {
            'success': True,
            'sources': {
                'yfinance': {
                    'name': 'Yahoo Finance',
                    'requires_api_key': False,
                    'free_tier': True
                },
                'alpha_vantage': {
                    'name': 'Alpha Vantage', 
                    'requires_api_key': True,
                    'free_tier': True
                },
                'financial_modeling_prep': {
                    'name': 'Financial Modeling Prep',
                    'requires_api_key': True,
                    'free_tier': True
                }
            }
        }

    @app.route('/api/stock/<symbol>')
    def get_stock_data(symbol):
        # Implementar obtención de datos real aquí
        return {
            'success': True, 
            'message': f'Datos de {symbol} obtenidos',
            'source': 'yfinance',
            'data': []  # Aquí irían los datos reales
        }

    @app.route('/api/compare/<symbol>')  
    def compare_sources(symbol):
        # Implementar comparación aquí
        return {
            'success': True,
            'summary': {'successful': 1, 'failed': 0},
            'results': {
                'yfinance': {
                    'success': True,
                    'data': []  # Datos de ejemplo
                }
            }
        }