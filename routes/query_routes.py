from fastapi import APIRouter, HTTPException
from typing import List
import logging
from datetime import datetime

from models.schemas import QueryRequest, QueryResult, QueryInfo
from services.postgres_service import PostgresService
from services.clickhouse_service import ClickHouseService
from services.queries import get_query_info, get_query_sql, get_query_by_id

logger = logging.getLogger(__name__)

router = APIRouter(prefix="/api", tags=["queries"])


@router.get("/queries", response_model=List[QueryInfo])
async def list_queries():
    """Lista todas las consultas disponibles"""
    try:
        queries = get_query_info()
        return queries
    except Exception as e:
        logger.error(f"Error listando consultas: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/queries/{query_id}")
async def get_query_detail(query_id: str):
    """Obtiene los detalles de una consulta"""
    try:
        query = get_query_by_id(query_id)
        if not query:
            raise HTTPException(
                status_code=404,
                detail=f"Consulta '{query_id}' no encontrada"
            )
        return query
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error obteniendo consulta: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))


@router.post("/execute", response_model=QueryResult)
async def execute_query(request: QueryRequest):
    """
    Ejecuta una consulta en la base de datos que se seleccione
    """
    try:
        # Validar base de datos
        if request.database not in ["postgres", "clickhouse"]:
            raise HTTPException(
                status_code=400,
                detail="Base de datos debe ser 'postgres' o 'clickhouse'"
            )

        sql = get_query_sql(request.query_id, request.database)

        if not sql:
            raise HTTPException(
                status_code=404,
                detail=f"Consulta '{request.query_id}' no encontrada"
            )

        logger.info(
            f"Ejecutando consulta '{request.query_id}' en {request.database}")

        if request.database == "postgres":
            columns, rows, execution_time = PostgresService.execute_query(sql)
        else:
            columns, rows, execution_time = ClickHouseService.execute_query(
                sql)

        logger.info(
            f"Consulta ejecutada en {execution_time:.4f}s - {len(rows)} filas")

        data = []
        for row in rows:
            row_dict = {}
            for i, column in enumerate(columns):
                value = row[i]
                if hasattr(value, 'isoformat'):
                    value = value.isoformat()
                elif isinstance(value, (bytes, bytearray)):
                    value = value.decode('utf-8')
                elif isinstance(value, float):
                    if value != value:
                        value = None
                    elif value == float('inf'):
                        value = "Infinity"
                    elif value == float('-inf'):
                        value = "-Infinity"
                row_dict[column] = value
            data.append(row_dict)

        query_info = get_query_by_id(request.query_id)

        return QueryResult(
            database=request.database,
            query_id=request.query_id,
            query_name=query_info.get('name', 'Unknown'),
            execution_time=round(execution_time, 4),
            row_count=len(rows),
            columns=columns,
            data=data,
            status="success",
            timestamp=datetime.now().isoformat()
        )

    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error ejecutando consulta: {str(e)}", exc_info=True)

        query_info = get_query_by_id(request.query_id)
        query_name = query_info.get(
            'name', 'Unknown') if query_info else 'Unknown'

        return QueryResult(
            database=request.database,
            query_id=request.query_id,
            query_name=query_name,
            execution_time=0,
            row_count=0,
            columns=[],
            data=[],
            status="error",
            error=str(e),
            timestamp=datetime.now().isoformat()
        )


@router.get("/queries/category/{category}")
async def get_queries_by_category(category: str):
    """Obtiene todas las consultas de una categoría"""
    try:
        from services.queries import get_queries_by_category
        queries = get_queries_by_category(category)

        if not queries:
            raise HTTPException(
                status_code=404,
                detail=f"No se encontraron consultas para la categoría '{category}'"
            )

        return queries
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error obteniendo consultas por categoría: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))
