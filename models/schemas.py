from pydantic import BaseModel
from typing import List, Dict, Any, Optional
from datetime import datetime


class QueryRequest(BaseModel):
    """Peticion para ejecutar una consulta"""
    query_id: str
    database: str


class QueryResult(BaseModel):
    """Resultado de ejecución de consulta"""
    database: str
    query_id: str
    query_name: str
    execution_time: float
    row_count: int
    columns: List[str]
    data: List[Dict[str, Any]]
    status: str
    error: Optional[str] = None
    timestamp: str


class QueryInfo(BaseModel):
    """Informacion de una consulta disponible"""
    id: str
    name: str
    category: str
    description: str


class HealthResponse(BaseModel):
    """Respuesta del health"""
    status: str
    postgres: str
    clickhouse: str
    timestamp: str
