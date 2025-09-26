"""

# -----------------------------------------------------------------------------
# docs/API.md - FALTABA COMPLETAMENTE
# -----------------------------------------------------------------------------
api_docs_content = """
# API Documentation

## Base URL
```
http://localhost:5000/api
```

## Authentication
No se requiere autenticación. Las API keys son opcionales para fuentes premium.

## Error Responses

Todas las respuestas siguen este formato:

```json
{
  "success": boolean,
  "message": string,
  "data": array|object
}
```

### Error Codes
- `400` - Bad Request (parámetros faltantes/inválidos)
- `500` - Internal Server Error
- `200` - Success

## Endpoints

### Health Check

#### GET /health
Verificar estado del servidor.

**Response:**
```json
{
  "status": "OK",
  "message": "Finance App funcionando correctamente",
  "timestamp": "2024-01-15T10:30:00"
}
```

### Sources

#### GET /sources
Obtener fuentes de datos disponibles.

**Response:**
```json
{
  "success": true,
  "sources": {
    "yfinance": {
      "name": "yfinance",
      "type": "yfinance", 
      "requires_api_key": false
    },
    "alpha_vantage": {
      "name": "Alpha Vantage",
      "type": "alpha_vantage",
      "requires_api_key": true
    }
  }
}
```

### Stock Data

#### GET /stock/{symbol}
Obtener datos de una acción específica.

**Parameters:**
- `symbol` (path) - Símbolo de la acción (ej: AAPL, INTC)
- `start_date` (query) - Fecha inicio (YYYY-MM-DD)
- `end_date` (query) - Fecha fin (YYYY-MM-DD)  
- `source` (query, optional) - Fuente de datos (default: yfinance)
- `api_key` (query, optional) - API key si es requerida

**Example:**
```
GET /stock/AAPL?start_date=2024-01-01&end_date=2024-01-31&source=yfinance
```

**Response:**
```json
{
  "success": true,
  "message": "Datos obtenidos: 21 registros",
  "source": "yfinance",
  "data": [
    {
      "date": "2024-01-01",
      "open": 185.50,
      "high": 187.20,
      "low": 184.80,
      "close": 186.10,
      "volume": 45000000,
      "is_bullish": true,
      "price_change": 0.60,
      "price_change_percent": 0.32
    }
  ]
}
```

#### GET /intc (Legacy)
Endpoint de compatibilidad para INTC.

Mismos parámetros que `/stock/INTC`.

### Analysis

#### GET /analyze/{symbol}
Análisis técnico completo de una acción.

**Parameters:**
- Mismos que `/stock/{symbol}`

**Response:**
```json
{
  "success": true,
  "symbol": "AAPL",
  "source": "yfinance",
  "data": [...], // Datos OHLCV
  "analysis": {
    "symbol": "AAPL",
    "source": "yfinance",
    "period": {
      "start": "2024-01-01",
      "end": "2024-01-31", 
      "total_days": 21
    },
    "price_metrics": {
      "latest_price": 186.10,
      "first_price": 182.50,
      "average_price": 184.30,
      "max_price": 187.20,
      "min_price": 181.80,
      "total_return_percent": 1.97,
      "volatility": 2.45
    },
    "volume_metrics": {
      "average_volume": 42500000,
      "total_volume": 892500000
    },
    "trend_analysis": {
      "bullish_days": 13,
      "bearish_days": 8,
      "bullish_percentage": 61.9,
      "longest_bull_streak": 4,
      "longest_bear_streak": 2
    },
    "extreme_days": {
      "best_day": {
        "date": "2024-01-15",
        "change_percent": 3.45,
        "price": 187.20
      },
      "worst_day": {
        "date": "2024-01-08", 
        "change_percent": -2.34,
        "price": 181.80
      }
    }
  }
}
```

### Comparison

#### GET /compare/{symbol}
Comparar datos de todas las fuentes disponibles.

**Parameters:**
- `symbol` (path) - Símbolo de la acción
- `start_date` (query) - Fecha inicio
- `end_date` (query) - Fecha fin
- `alpha_vantage_key` (query, optional) - API key Alpha Vantage
- `fmp_key` (query, optional) - API key FMP
- `quandl_key` (query, optional) - API key Quandl

**Response:**
```json
{
  "success": true,
  "symbol": "AAPL",
  "results": {
    "yfinance": {
      "success": true,
      "message": "Datos obtenidos: 21 registros",
      "data": [...]
    },
    "Alpha Vantage": {
      "success": false,
      "message": "API key required",
      "data": []
    },
    "Financial Modeling Prep": {
      "success": true,
      "message": "Datos obtenidos: 21 registros", 
      "data": [...]
    }
  },
  "summary": {
    "total_sources": 4,
    "successful": 2,
    "failed": 2
  }
}
```

## Rate Limits

### Free Sources
- **yfinance**: Sin límites conocidos
- **pandas_datareader**: Sin límites conocidos

### Premium Sources (con API key)
- **Alpha Vantage**: 5 requests/minute, 500/day (free tier)
- **Financial Modeling Prep**: 250 requests/day (free tier)
- **Quandl**: 50 requests/day (free tier)

## Error Handling

### Common Errors

**Missing Parameters:**
```json
{
  "success": false,
  "message": "start_date y end_date son requeridos",
  "data": []
}
```

**Invalid Date Format:**
```json
{
  "success": false,
  "message": "Formato de fecha inválido. Use YYYY-MM-DD",
  "data": []
}
```

**Data Source Error:**
```json
{
  "success": false,
  "message": "Error en yfinance: No data found for symbol",
  "data": []
}
```

**API Key Required:**
```json
{
  "success": false,
  "message": "API key required for Alpha Vantage",
  "data": []
}
```

## Examples

### Python
```python
import requests

# Obtener datos básicos
response = requests.get(
    'http://localhost:5000/api/stock/AAPL',
    params={
        'start_date': '2024-01-01',
        'end_date': '2024-01-31'
    }
)

data = response.json()
if data['success']:
    prices = data['data']
    latest_price = prices[-1]['close']
    print(f"Precio actual AAPL: ${latest_price}")

# Análisis completo
analysis_response = requests.get(
    'http://localhost:5000/api/analyze/AAPL',
    params={
        'start_date': '2024-01-01',
        'end_date': '2024-01-31'
    }
)

analysis = analysis_response.json()
if analysis['success']:
    metrics = analysis['analysis']['price_metrics']
    print(f"Retorno total: {metrics['total_return_percent']}%")
    print(f"Volatilidad: {metrics['volatility']}")
```

### JavaScript
```javascript
// Fetch datos
const response = await fetch(
  '/api/stock/AAPL?start_date=2024-01-01&end_date=2024-01-31'
);

const data = await response.json();
if (data.success) {
  const latestPrice = data.data[data.data.length - 1].close;
  console.log(`Precio actual AAPL: ${latestPrice}`);
}

// Comparar fuentes
const compareResponse = await fetch(
  '/api/compare/AAPL?start_date=2024-01-01&end_date=2024-01-31'
);

const comparison = await compareResponse.json();
if (comparison.success) {
  console.log(`Fuentes exitosas: ${comparison.summary.successful}`);
}
```

### cURL
```bash
# Obtener datos básicos
curl "http://localhost:5000/api/stock/AAPL?start_date=2024-01-01&end_date=2024-01-31"

# Análisis con fuente específica
curl "# ==============================================================================
# REVISIÓN DE CÓDIGO - PARTES FALTANTES E INCOMPLETAS
# ==============================================================================

# 🔍 ANÁLISIS: He revisado todo el código y encontré varias partes faltantes o incompletas

print("🔍 REVISIÓN COMPLETA DEL CÓDIGO")
print("="*60)
print()

# ==============================================================================
# 1. ARCHIVOS __init__.py FALTANTES
# ==============================================================================

print("📁 1. ARCHIVOS __init__.py FALTANTES:")
print()

# -----------------------------------------------------------------------------
# app/core/__init__.py
# -----------------------------------------------------------------------------
"""
'''
Núcleo de la aplicación - Entities, Use Cases, Interfaces
'''
"""

# -----------------------------------------------------------------------------
# app/core/entities/__init__.py
# -----------------------------------------------------------------------------
"""
'''
Entidades de dominio
'''

from .stock_data import StockData, StockPrice

__all__ = ['StockData', 'StockPrice']
"""

# -----------------------------------------------------------------------------
# app/core/use_cases/__init__.py
# -----------------------------------------------------------------------------
"""
'''
Casos de uso - Lógica de negocio
'''

from .get_stock_data import GetStockDataUseCase, GetStockDataRequest, GetStockDataResponse
from .analyze_stock import AnalyzeStockUseCase, StockAnalysisResult
from .compare_sources import CompareSourcesUseCase, CompareSourcesRequest, CompareSourcesResponse

__all__ = [
    'GetStockDataUseCase', 'GetStockDataRequest', 'GetStockDataResponse',
    'AnalyzeStockUseCase', 'StockAnalysisResult',
    'CompareSourcesUseCase', 'CompareSourcesRequest', 'CompareSourcesResponse'
]
"""

# -----------------------------------------------------------------------------
# app/core/interfaces/__init__.py
# -----------------------------------------------------------------------------
"""
'''
Interfaces - Contratos del dominio
'''

from .data_source_interface import DataSourceInterface, DataSourceError
from .repository_interface import RepositoryInterface

__all__ = ['DataSourceInterface', 'DataSourceError', 'RepositoryInterface']
"""

# -----------------------------------------------------------------------------
# app/infrastructure/__init__.py
# -----------------------------------------------------------------------------
"""
'''
Infraestructura - Frameworks & Drivers
'''
"""

# -----------------------------------------------------------------------------
# app/infrastructure/data_sources/__init__.py
# -----------------------------------------------------------------------------
"""
'''
Fuentes de datos
'''

from .yfinance_source import YFinanceSource
from .alpha_vantage_source import AlphaVantageSource
from .fmp_source import FMPSource
from .pandas_datareader_source import PandasDataReaderSource
from .data_source_factory import DataSourceFactory, DataSourceType

__all__ = [
    'YFinanceSource', 'AlphaVantageSource', 'FMPSource', 'PandasDataReaderSource',
    'DataSourceFactory', 'DataSourceType'
]
"""

# -----------------------------------------------------------------------------
# app/infrastructure/web/__init__.py
# -----------------------------------------------------------------------------
"""
'''
Capa web
'''
"""

# -----------------------------------------------------------------------------
# app/infrastructure/web/api/__init__.py
# -----------------------------------------------------------------------------
"""
'''
API endpoints
'''

from .stock_endpoints import stock_bp
from .health_endpoints import health_bp

__all__ = ['stock_bp', 'health_bp']
"""

# -----------------------------------------------------------------------------
# app/adapters/__init__.py
# -----------------------------------------------------------------------------
"""
'''
Adaptadores - Interface Adapters
'''

from .stock_controller import StockController
from .data_transformer import StockDataTransformer

__all__ = ['StockController', 'StockDataTransformer']
"""

print("   ✓ Todos los archivos __init__.py definidos")
print()