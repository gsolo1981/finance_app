
# -----------------------------------------------------------------------------
# docs/README.md - FALTABA COMPLETAMENTE
# -----------------------------------------------------------------------------
readme_content = """
# Finance App - Análisis de Acciones con Arquitectura Limpia

Una aplicación completa para análisis de datos financieros construida con arquitectura limpia.

## 🏗️ Arquitectura

Este proyecto implementa **Clean Architecture** con separación clara de responsabilidades:

- **🔵 Core (Núcleo)**: Entidades + Casos de Uso + Interfaces
- **🟡 Adapters (Adaptadores)**: Controladores + Transformadores
- **🔴 Infrastructure (Infraestructura)**: APIs + Web + Configuración

## 🚀 Características

- ✅ **Múltiples fuentes de datos**: yfinance, Alpha Vantage, FMP, pandas_datareader
- ✅ **Análisis técnico avanzado**: Volatilidad, tendencias, métricas
- ✅ **Comparación automática** de fuentes
- ✅ **Frontend moderno** con gráficos interactivos
- ✅ **API REST completa**
- ✅ **Cache inteligente**
- ✅ **Tests automatizados**

## 📦 Instalación

### Requisitos
- Python 3.11+
- pip

### Pasos
```bash
# Clonar repositorio
git clone <tu-repo>
cd finance-app

# Crear entorno virtual
python -m venv venv
source venv/bin/activate  # Linux/Mac
# venv\\Scripts\\activate  # Windows

# Instalar dependencias
pip install -r requirements.txt

# Configurar variables de entorno (opcional)
cp .env.example .env
# Editar .env con tus API keys
```

## 🏃‍♂️ Ejecución

### Desarrollo
```bash
python run.py
```

### Producción con Docker
```bash
docker-compose up -d
```

## 📡 API Endpoints

### Básicos
- `GET /api/health` - Estado del servidor
- `GET /api/sources` - Fuentes disponibles

### Datos de Stock
- `GET /api/stock/<symbol>?source=yfinance&start_date=2024-01-01&end_date=2024-01-31`
- `GET /api/intc` - Endpoint legacy para INTC

### Análisis
- `GET /api/analyze/<symbol>` - Análisis completo
- `GET /api/compare/<symbol>` - Comparar todas las fuentes

## 🔧 Configuración

### Variables de Entorno (.env)
```env
# Aplicación
DEBUG=True
PORT=5000
HOST=0.0.0.0

# API Keys (opcional)
ALPHA_VANTAGE_API_KEY=tu_key_aqui
FMP_API_KEY=tu_key_aqui
QUANDL_API_KEY=tu_key_aqui
```

## 🧪 Testing

```bash
# Ejecutar tests
pytest

# Con cobertura
pytest --cov=app

# Tests específicos
pytest tests/unit/
pytest tests/integration/
```

## 📊 Uso

### Frontend Web
1. Ir a `http://localhost:5000`
2. Seleccionar símbolo (INTC, AAPL, MSFT...)
3. Elegir rango de fechas
4. Seleccionar fuente o "Comparar Todas"
5. Ver análisis y gráficos

### API Programática
```python
import requests

# Obtener datos
response = requests.get(
    'http://localhost:5000/api/stock/AAPL',
    params={
        'start_date': '2024-01-01',
        'end_date': '2024-01-31',
        'source': 'yfinance'
    }
)

data = response.json()
print(f"Precio actual: ${data['data'][-1]['close']}")
```

## 🔄 Extensión

### Agregar Nueva Fuente de Datos
1. Implementar `DataSourceInterface` en `infrastructure/data_sources/`
2. Registrar en `DataSourceFactory`
3. Agregar tests correspondientes

### Agregar Nuevo Caso de Uso
1. Crear en `core/use_cases/`
2. Implementar lógica de negocio pura
3. Agregar endpoint en `infrastructure/web/api/`

## 📁 Estructura del Proyecto

```
finance_app/
├── app/
│   ├── core/                    # 🔵 Núcleo
│   │   ├── entities/           # Entidades de dominio
│   │   ├── use_cases/          # Casos de uso
│   │   └── interfaces/         # Contratos
│   ├── adapters/               # 🟡 Adaptadores
│   │   ├── stock_controller.py
│   │   └── data_transformer.py
│   └── infrastructure/         # 🔴 Infraestructura
│       ├── data_sources/       # Fuentes de datos
│       ├── repositories/       # Repositorios
│       ├── web/               # Web + API
│       └── config/            # Configuración
├── tests/                      # Tests
├── docs/                       # Documentación
├── requirements.txt
├── run.py
└── docker-compose.yml
```

## 🤝 Contribuir

1. Fork del proyecto
2. Crear rama feature (`git checkout -b feature/nueva-funcionalidad`)
3. Commit cambios (`git commit -am 'Agregar nueva funcionalidad'`)
4. Push a la rama (`git push origin feature/nueva-funcionalidad`)
5. Crear Pull Request

## 📄 Licencia

MIT License - ver archivo LICENSE