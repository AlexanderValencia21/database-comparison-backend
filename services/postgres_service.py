import psycopg2
import time
import logging
from typing import Dict, List, Any, Tuple
from datetime import datetime
from config.database import settings

logger = logging.getLogger(__name__)


class PostgresService:
    """Servicio para ejecutar consultas en PostgreSQL"""

    @staticmethod
    def get_connection():
        """conexión a PostgreSQL"""
        try:
            conn = psycopg2.connect(
                host=settings.POSTGRES_HOST,
                port=settings.POSTGRES_PORT,
                database=settings.POSTGRES_DATABASE,
                user=settings.POSTGRES_USER,
                password=settings.POSTGRES_PASSWORD
            )
            conn.autocommit = True
            return conn
        except Exception as e:
            logger.error(f"Error conectando a PostgreSQL: {str(e)}")
            raise

    @staticmethod
    def execute_query(query: str) -> Tuple[List[str], List[tuple], float]:
        """
        Ejecuta consulta
        """
        conn = None
        cursor = None
        try:
            conn = PostgresService.get_connection()
            cursor = conn.cursor()
            start_time = time.time()
            cursor.execute(query)
            results = cursor.fetchall()
            end_time = time.time()
            execution_time = end_time - start_time
            columns = [desc[0]
                       for desc in cursor.description] if cursor.description else []
            return columns, results, execution_time

        except Exception as e:
            logger.error(f"Error ejecutando query en PostgreSQL: {str(e)}")
            raise
        finally:
            if cursor:
                cursor.close()
            if conn:
                conn.close()

    @staticmethod
    def test_connection() -> bool:
        """Verifica conexion"""
        conn = None
        try:
            conn = PostgresService.get_connection()
            cursor = conn.cursor()
            cursor.execute("SELECT 1;")
            cursor.close()
            return True
        except Exception as e:
            logger.error(f"Error en test de conexión PostgreSQL: {str(e)}")
            return False
        finally:
            if conn:
                conn.close()
