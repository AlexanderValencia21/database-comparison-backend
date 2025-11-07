import requests
import time
import logging
import json
from typing import Dict, List, Any, Tuple
from datetime import datetime
from config.database import settings

logger = logging.getLogger(__name__)


class ClickHouseService:
    """Servicio para ejecutar consultas por HTTP"""

    @staticmethod
    def get_base_url() -> str:
        """ URL de ClickHouse"""
        return f"http://{settings.CLICKHOUSE_HOST}:{settings.CLICKHOUSE_PORT}"

    @staticmethod
    def execute_query(query: str) -> Tuple[List[str], List[tuple], float]:
        """
        Ejecuta consulta
        """
        try:
            base_url = ClickHouseService.get_base_url()

            auth = (settings.CLICKHOUSE_USER,
                    settings.CLICKHOUSE_PASSWORD) if settings.CLICKHOUSE_PASSWORD else None
            start_time = time.time()
            response = requests.post(
                base_url,
                params={
                    'database': settings.CLICKHOUSE_DATABASE,
                    'query': query,
                    'default_format': 'JSONEachRow'
                },
                headers={'Content-Type': 'application/x-www-form-urlencoded'},
                auth=auth,
                timeout=60
            )

            end_time = time.time()
            execution_time = end_time - start_time

            if response.status_code != 200:
                raise Exception(f"ClickHouse error: {response.text}")

            result_text = response.text.strip()

            if not result_text:
                return [], [], execution_time

            rows = []
            columns = []

            for line in result_text.split('\n'):
                if line.strip():
                    row_dict = json.loads(line)

                    if not columns:
                        columns = list(row_dict.keys())

                    row_tuple = tuple(row_dict.get(col) for col in columns)
                    rows.append(row_tuple)

            logger.info(
                f"ClickHouse ejecutó consulta: {len(rows)} filas, {execution_time:.4f}s")

            return columns, rows, execution_time

        except Exception as e:
            logger.error(f"Error ejecutando query en ClickHouse: {str(e)}")
            raise

    @staticmethod
    def test_connection() -> bool:
        """Verifica conexion"""
        try:
            base_url = ClickHouseService.get_base_url()
            auth = (settings.CLICKHOUSE_USER,
                    settings.CLICKHOUSE_PASSWORD) if settings.CLICKHOUSE_PASSWORD else None

            response = requests.get(
                f"{base_url}/ping",
                auth=auth,
                timeout=5
            )

            return response.status_code == 200 and response.text.strip() == "Ok."
        except Exception as e:
            logger.error(f"Error en test de conexión ClickHouse: {str(e)}")
            return False
