# 🏗️ ARQUITECTURA LIMPIA - ESTRUCTURA DEL PROYECTO

## 📁 Estructura de Directorios

```
finance_app/
│
├── 📁 app/                          # Aplicación principal
│   ├── __init__.py
│   ├── main.py                      # Punto de entrada Flask
│   │
│   ├── 📁 core/                     # Núcleo de la aplicación (Entities + Use Cases)
│   │   ├── __init__.py
│   │   ├── 📁 entities/             # Entidades de dominio
│   │   │   ├── __init__.py
│   │   │   ├── stock_data.py        # Entidad StockData
│   │   │   └── market_data.py       # Entidad MarketData
│   │   │
│   │   ├── 📁 use_cases/            # Casos de uso (lógica de negocio)
│   │   │   ├── __init__.py
│   │   │   ├── get_stock_data.py    # UC: Obtener datos de stock
│   │   │   ├── analyze_stock.py     # UC: Analizar stock
│   │   │   └── compare_sources.py   # UC: Comparar fuentes
│   │   │
│   │   └── 📁 interfaces/           # Interfaces (Contratos)
│   │       ├── __init__.py
│   │       ├── data_source_interface.py
│   │       └── repository_interface.py
│   │
│   ├── 📁 infrastructure/           # Infraestructura (Frameworks & Drivers)
│   │   ├── __init__.py
│   │   ├── 📁 data_sources/         # Implementaciones de fuentes de datos
│   │   │   ├── __init__.py
│   │   │   ├── yfinance_source.py   # Implementación yfinance
│   │   │   ├── alpha_vantage_source.py
│   │   │   └── data_source_factory.py
│   │   │
│   │   ├── 📁 repositories/         # Implementaciones de repositorios
│   │   │   ├── __init__.py
│   │   │   └── stock_repository.py
│   │   │
│   │   ├── 📁 web/                  # Capa de presentación web
│   │   │   ├── __init__.py
│   │   │   ├── 📁 api/              # API REST
│   │   │   │   ├── __init__.py
│   │   │   │   ├── stock_endpoints.py
│   │   │   │   └── health_endpoints.py
│   │   │   │
│   │   │   ├── 📁 templates/        # Templates HTML
│   │   │   │   └── index.html
│   │   │   │
│   │   │   └── 📁 static/           # Archivos estáticos
│   │   │       ├── css/
│   │   │       ├── js/
│   │   │       └── img/
│   │   │
│   │   └── 📁 config/               # Configuraciones
│   │       ├── __init__.py
│   │       ├── settings.py
│   │       └── logging_config.py
│   │
│   └── 📁 adapters/                 # Adaptadores (Interface Adapters)
│       ├── __init__.py
│       ├── stock_controller.py      # Controlador principal
│       └── data_transformer.py      # Transformador de datos
│
├── 📁 tests/                        # Tests
│   ├── __init__.py
│   ├── 📁 unit/
│   ├── 📁 integration/
│   └── 📁 fixtures/
│
├── 📁 docs/                         # Documentación
│   ├── README.md
│   ├── API.md
│   └── ARCHITECTURE.md
│
├── 📄 requirements.txt              # Dependencias
├── 📄 .env.example                 # Variables de entorno ejemplo
├── 📄 .gitignore
├── 📄 docker-compose.yml           # Docker (opcional)
└── 📄 run.py                       # Script de ejecución
```

## 🎯 Principios de Arquitectura Limpia Aplicados

### 🔵 1. **Entities (Entidades)**
- **Ubicación**: `app/core/entities/`
- **Responsabilidad**: Modelos de dominio puros
- **Sin dependencias externas**

### 🟢 2. **Use Cases (Casos de Uso)**
- **Ubicación**: `app/core/use_cases/`
- **Responsabilidad**: Lógica de negocio específica
- **Orquesta las entidades**

### 🟡 3. **Interface Adapters**
- **Ubicación**: `app/adapters/`
- **Responsabilidad**: Convertir datos entre capas
- **Controladores, Presenters, Gateways**

### 🔴 4. **Frameworks & Drivers**
- **Ubicación**: `app/infrastructure/`
- **Responsabilidad**: Detalles técnicos
- **Flask, APIs externas, bases de datos**

## 🔄 Flujo de Dependencias

```
┌─────────────────────────────────────────────────────────┐
│                    WEB/API                              │
│              (Framework & Drivers)                      │
└────────────────────┬────────────────────────────────────┘
                     │
┌────────────────────▼────────────────────────────────────┐
│                ADAPTERS                                 │
│           (Interface Adapters)                          │
└────────────────────┬────────────────────────────────────┘
                     │
┌────────────────────▼────────────────────────────────────┐
│               USE CASES                                 │
│            (Application Business Rules)                 │
└────────────────────┬────────────────────────────────────┘
                     │
┌────────────────────▼────────────────────────────────────┐
│               ENTITIES                                  │
│           (Enterprise Business Rules)                   │
└─────────────────────────────────────────────────────────┘
```

## 🚀 Plan de Migración (Próximos pasos)

### **Fase 1: Estructura Base** ✅
- [x] Definir estructura de directorios
- [ ] Crear archivos base vacíos
- [ ] Configurar imports y __init__.py

### **Fase 2: Entidades y Casos de Uso**
- [ ] Migrar lógica de StockData a entidades
- [ ] Crear casos de uso principales
- [ ] Definir interfaces

### **Fase 3: Infraestructura**
- [ ] Refactorizar yfinance a data source
- [ ] Implementar repositorios
- [ ] Separar configuración

### **Fase 4: Adaptadores y Web**
- [ ] Crear controladores
- [ ] Separar frontend del backend
- [ ] Implementar API REST limpia

### **Fase 5: Testing y Documentación**
- [ ] Tests unitarios
- [ ] Tests de integración
- [ ] Documentación completa

## 🎯 Beneficios de esta Arquitectura

✅ **Testeable**: Cada capa se puede testear independientemente
✅ **Mantenible**: Código organizado y separado por responsabilidades  
✅ **Escalable**: Fácil agregar nuevas fuentes de datos o casos de uso
✅ **Flexible**: Cambiar framework sin afectar lógica de negocio
✅ **Reutilizable**: Casos de uso independientes del framework

## 🛠️ Tecnologías por Capa

- **Entities**: Python puro (dataclasses, Pydantic)
- **Use Cases**: Python puro + interfaces
- **Adapters**: Python + validaciones
- **Infrastructure**: Flask, yfinance, requests, etc.

¿Empezamos con la **Fase 1** creando la estructura base?