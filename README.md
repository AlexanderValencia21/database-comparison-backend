<div align="center">

![Universidad del Valle](https://encrypted-tbn0.gstatic.com/images?q=tbn:ANd9GcTeLzMYkMMYGwfHHZERqpXr6wQBWtA7CXO1Ow&s)

# Backend del Sistema de Comparación de Rendimiento: PostgreSQL vs ClickHouse

**Proyecto de Trabajo de Grado**

Jhon Alexander Valencia Hilamo

Universidad del Valle

Ingeniería de Sistemas

</div>

## Descripción del Proyecto

Este proyecto es parte de mi trabajo de grado Comparación Entre Bases De Datos Orientadas A Columnas Y Orientadas A Filas En El Entorno De Una Bodega De Datos y tiene como objetivo realizar una comparación exhaustiva del rendimiento entre dos tipos de bases de datos:

- **PostgreSQL**: Base de datos relacional orientada a filas (RDBMS tradicional)
- **ClickHouse**: Base de datos analítica orientada a columnas (OLAP)

El sistema implementa una API REST que permite ejecutar diferentes tipos de consultas sobre ambas bases de datos, midiendo y comparando métricas de rendimiento como tiempo de ejecución, uso de recursos y eficiencia en operaciones analíticas.

## Objetivo del Estudio

El propósito de este trabajo es demostrar las diferencias de rendimiento entre bases de datos tradicionales y bases de datos columnares en escenarios de bodegas de datos, ayudando a comprender cuándo es más apropiado utilizar cada tecnología.

## Tecnologías Utilizadas

### Backend
- **Python**: Lenguaje de programación principal
- **FastAPI**: Framework web moderno para crear APIs REST
- **Uvicorn**: Servidor ASGI de alto rendimiento
- **Pydantic**: Validación de datos y settings management

### Bases de Datos
- **PostgreSQL**: Base de datos relacional tradicional
- **ClickHouse**: Base de datos columnar para análisis en tiempo real

### Librerías de Conexión
- **psycopg2**: Driver para PostgreSQL
- **clickhouse-driver**: Driver oficial para ClickHouse

## Estructura del Proyecto

```
database-comparison-backend/
│
├── config/
│   ├── __init__.py
│   └── database.py          # Configuración de conexiones a bases de datos
│
├── models/
│   ├── __init__.py
│   └── schemas.py           # Modelos Pydantic para validación
│
├── routes/
│   ├── __init__.py
│   └── query_routes.py      # Endpoints de la API
│
├── services/
│   ├── __init__.py
│   ├── postgres_service.py  # Lógica para PostgreSQL
│   ├── clickhouse_service.py # Lógica para ClickHouse
│   └── queries.py           # Catálogo de consultas de prueba
│
├── .env                     # Variables de entorno 
├── .gitignore
├── main.py                  # Archivo principal de la aplicacion
├── requirements.txt         # Dependencias del proyecto
└── README.md
```

## Instalación y Configuración

### Prerrequisitos

- Python 3.8 o superior
- PostgreSQL 12 o superior
- ClickHouse 21.0 o superior
- pip (gestor de paquetes de Python)

### Paso 1: Clonar el Repositorio

```bash
git clone https://github.com/AlexanderValencia21/database-comparison-backend.git
cd database-comparison-backend
```

### Paso 2: Crear Entorno Virtual

```bash
python -m venv venv

# En Windows
venv\Scripts\activate

# En Linux/Mac
source venv/bin/activate
```

### Paso 3: Instalar Dependencias

```bash
pip install -r requirements.txt
```

### Paso 4: Configurar Variables de Entorno

Crear un archivo `.env` en la raíz del proyecto con las siguientes variables:

```env
# Configuración API
API_HOST=0.0.0.0
API_PORT=8000
API_RELOAD=True

# Configuración PostgreSQL
POSTGRES_HOST=localhost
POSTGRES_PORT=5432
POSTGRES_DB=nombre_base_datos
POSTGRES_USER=usuario
POSTGRES_PASSWORD=contraseña

# Configuración ClickHouse
CLICKHOUSE_HOST=localhost
CLICKHOUSE_PORT=puerto_expuesto_en_docker
CLICKHOUSE_DB=nombre_base_datos
CLICKHOUSE_USER=default
CLICKHOUSE_PASSWORD=
```

### Paso 5: Ejecutar la Aplicación

```bash
python main.py
```

La API estará disponible en `http://localhost:8000`


### Endpoints Principales

#### `GET /`
Información general de la API

#### `GET /health`
Verifica el estado de las conexiones a las bases de datos

**Respuesta:**
```json
{
  "status": "healthy",
  "postgres": "connected",
  "clickhouse": "connected",
  "timestamp": "2024-10-23T16:05:00"
}
```

#### `GET /api/queries`
Lista todas las consultas disponibles para pruebas

#### `GET /api/queries/{query_id}`
Obtiene los detalles de una consulta específica

#### `POST /api/execute`
Ejecuta una consulta en ambas bases de datos y compara resultados

#### `GET /api/queries/category/{category}`
Filtra consultas por categoría (aggregation, filtering, join, etc.)

## Casos de Uso y Pruebas

El sistema incluye diferentes tipos de consultas para evaluar:

1. **Agregaciones**: SUM, AVG, COUNT, MAX, MIN
2. **Filtrado**: WHERE con múltiples condiciones
3. **JOINs**: Combinación de tablas
4. **GROUP BY**: Agrupaciones complejas
5. **Ordenamiento**: ORDER BY con grandes volúmenes
6. **Consultas analíticas**: Window functions, CTEs

## Consideraciones Técnicas

- Los tiempos de ejecución se miden en milisegundos
- Cada consulta puede ejecutarse con diferentes límites de datos
- El sistema verifica automáticamente las conexiones al iniciar
- Se implementa CORS para permitir integración con frontend

## Autor

Proyecto desarrollado como parte del trabajo de grado


