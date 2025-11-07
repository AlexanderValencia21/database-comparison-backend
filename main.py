from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
import logging
from datetime import datetime

from config.database import settings
from models.schemas import HealthResponse
from services.postgres_service import PostgresService
from services.clickhouse_service import ClickHouseService
from routes.query_routes import router as query_router

# Configurar logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

# Crear aplicación FastAPI
app = FastAPI(
    title="Database Comparison API",
    description="API para comparar rendimiento entre PostgreSQL (orientada a filas) y ClickHouse (orientada a columnas)",
    version="1.0.0",
    docs_url="/docs",
    redoc_url="/redoc"
)

# Configurar CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(query_router)


@app.on_event("startup")
async def startup_event():
    """Evento que se ejecuta al iniciar la aplicación"""
    logger.info("=== Iniciando Database Comparison API ===")
    logger.info(
        f"PostgreSQL: {settings.POSTGRES_HOST}:{settings.POSTGRES_PORT}")
    logger.info(
        f"ClickHouse: {settings.CLICKHOUSE_HOST}:{settings.CLICKHOUSE_PORT}")
    postgres_ok = PostgresService.test_connection()
    clickhouse_ok = ClickHouseService.test_connection()
    logger.info(
        f"PostgreSQL: {'Conectado' if postgres_ok else 'Error de conexión'}")
    logger.info(
        f"ClickHouse: {'Conectado' if clickhouse_ok else 'Error de conexión'}")


@app.on_event("shutdown")
async def shutdown_event():
    """Evento que se ejecuta al cerrar la aplicación"""
    logger.info("=== Cerrando Database Comparison API ===")


@app.get("/")
async def root():
    return {
        "message": "Database Comparison API - PostgreSQL vs ClickHouse",
        "version": "1.0.0",
        "status": "running",
        "documentation": {
            "swagger": "/docs",
            "redoc": "/redoc"
        },
        "endpoints": {
            "health": "/health",
            "queries_list": "/api/queries",
            "query_detail": "/api/queries/{query_id}",
            "execute_query": "/api/execute",
            "queries_by_category": "/api/queries/category/{category}"
        }
    }


@app.get("/health", response_model=HealthResponse)
async def health_check():
    """
    Verifica el estado de las conexiones a las bases de datos
    """
    try:
        postgres_status = "connected" if PostgresService.test_connection() else "disconnected"
        clickhouse_status = "connected" if ClickHouseService.test_connection() else "disconnected"

        overall_status = "healthy" if postgres_status == "connected" and clickhouse_status == "connected" else "unhealthy"

        return HealthResponse(
            status=overall_status,
            postgres=postgres_status,
            clickhouse=clickhouse_status,
            timestamp=datetime.now().isoformat()
        )
    except Exception as e:
        logger.error(f"Error en health check: {str(e)}")
        return HealthResponse(
            status="unhealthy",
            postgres="error",
            clickhouse="error",
            timestamp=datetime.now().isoformat()
        )


if __name__ == "__main__":
    import uvicorn

    logger.info(
        f"Iniciando servidor en {settings.API_HOST}:{settings.API_PORT}")

    uvicorn.run(
        "main:app",
        host=settings.API_HOST,
        port=settings.API_PORT,
        reload=settings.API_RELOAD,
        log_level="info"
    )
