"""
Catálogo de consultas para PostgreSQL vs ClickHouse
"""

QUERIES = {
    'normal_1_ventas_por_mes': {
        'category': 'normal',
        'name': 'Ventas totales por mes',
        'description': 'Agregación simple por periodo temporal',
        'sql_postgres': """
        SELECT
            EXTRACT(YEAR FROM (ModifiedDate AT TIME ZONE 'America/Bogota' AT TIME ZONE 'UTC')) as año,
            EXTRACT(MONTH FROM (ModifiedDate AT TIME ZONE 'America/Bogota' AT TIME ZONE 'UTC')) as mes,
            SUM(LineTotal) as ventas_totales,
            COUNT(*) as numero_transacciones
        FROM synthetic_sales_details_5
        WHERE ModifiedDate >= '2023-01-01'
        GROUP BY
            EXTRACT(YEAR FROM (ModifiedDate AT TIME ZONE 'America/Bogota' AT TIME ZONE 'UTC')),
            EXTRACT(MONTH FROM (ModifiedDate AT TIME ZONE 'America/Bogota' AT TIME ZONE 'UTC'))
        ORDER BY año, mes;
        """,
        'sql_clickhouse': """
        SELECT
            toYear(toTimeZone(ModifiedDate, 'America/Bogota')) as anio,
            toMonth(toTimeZone(ModifiedDate, 'America/Bogota')) as mes,
            SUM(LineTotal) as ventas_totales,
            COUNT(*) as numero_transacciones
        FROM synthetic_sales_details_5
        WHERE ModifiedDate >= '2023-01-01'
        GROUP BY
            toYear(toTimeZone(ModifiedDate, 'America/Bogota')),
            toMonth(toTimeZone(ModifiedDate, 'America/Bogota'))
        ORDER BY anio, mes
        """
    },

    'normal_2_productos_mas_vendidos': {
        'category': 'normal',
        'name': 'Top 20 productos más vendidos',
        'description': 'Análisis de productos con múltiples agregaciones',
        'sql': """
        SELECT
            ProductID,
            SUM(OrderQty) as cantidad_total_vendida,
            SUM(LineTotal) as ingresos_totales,
            COUNT(DISTINCT SalesOrderID) as ordenes_distintas,
            AVG(UnitPrice) as precio_promedio
        FROM synthetic_sales_details_5
        GROUP BY ProductID
        ORDER BY cantidad_total_vendida DESC
        LIMIT 20;
        """
    },

    'normal_3_analisis_descuentos': {
        'category': 'normal',
        'name': 'Análisis de descuentos por rango de precios',
        'description': 'Consulta con expresiones CASE y segmentación',
        'sql': """
        SELECT
            CASE
                WHEN UnitPrice < 100 THEN 'Bajo (< $100)'
                WHEN UnitPrice BETWEEN 100 AND 500 THEN 'Medio ($100-$500)'
                WHEN UnitPrice BETWEEN 500 AND 1000 THEN 'Alto ($500-$1000)'
                ELSE 'Premium (> $1000)'
            END as rango_precio,
            AVG(UnitPriceDiscount) as descuento_promedio,
            SUM(CASE WHEN UnitPriceDiscount > 0 THEN 1 ELSE 0 END) as ordenes_con_descuento,
            COUNT(*) as total_ordenes
        FROM synthetic_sales_details_5
        GROUP BY
            CASE
                WHEN UnitPrice < 100 THEN 'Bajo (< $100)'
                WHEN UnitPrice BETWEEN 100 AND 500 THEN 'Medio ($100-$500)'
                WHEN UnitPrice BETWEEN 500 AND 1000 THEN 'Alto ($500-$1000)'
                ELSE 'Premium (> $1000)'
            END
        ORDER BY descuento_promedio DESC;
        """
    },

    # ==================== CONSULTAS ERROR ====================
    'error_1_full_scan': {
        'category': 'error',
        'name': 'Full table scan sin índices',
        'description': 'Búsqueda con LIKE que requiere examinar toda la tabla',
        'sql': """
        SELECT
            SalesOrderID,
            SalesOrderDetailID,
            ProductID,
            LineTotal,
            CarrierTrackingNumber
        FROM synthetic_sales_details_5
        WHERE CarrierTrackingNumber LIKE '%TR54321%'
        ORDER BY LineTotal DESC;
        """
    },

    'error_2_filtrado_especifico': {
        'category': 'error',
        'name': 'Análisis de productos estrella',
        'description': 'Identificar los productos más rentables que cumplen criterios específicos',
        'sql_postgres': """
        SELECT
            ProductID,
            COUNT(*) as total_ventas,
            SUM(LineTotal) as ventas_totales,
            AVG(UnitPrice) as precio_promedio,
            AVG(OrderQty) as cantidad_promedio
        FROM synthetic_sales_details_5
        WHERE UnitPrice > 100
            AND OrderQty > 2
            AND LineTotal > 200
            AND EXTRACT(YEAR FROM (ModifiedDate AT TIME ZONE 'America/Bogota' AT TIME ZONE 'UTC')) >= 2023
        GROUP BY ProductID
        HAVING COUNT(*) > 50
        ORDER BY ventas_totales DESC;
        """,
        'sql_clickhouse': """
        SELECT
            ProductID,
            COUNT(*) as total_ventas,
            SUM(LineTotal) as ventas_totales,
            AVG(UnitPrice) as precio_promedio,
            AVG(OrderQty) as cantidad_promedio
        FROM synthetic_sales_details_5
        WHERE UnitPrice > 100
            AND OrderQty > 2
            AND LineTotal > 200
            AND toYear(toTimeZone(ModifiedDate, 'America/Bogota')) >= 2023
        GROUP BY ProductID
        HAVING COUNT(*) > 50
        ORDER BY ventas_totales DESC;
        """
    },

    'error_3_ordenamiento_multiple': {
        'category': 'error',
        'name': 'Ordenamiento complejo por múltiples criterios',
        'description': 'Ordenamiento de registros por 4 criterios',
        'sql_postgres': """
        SELECT
            SalesOrderID,
            ProductID,
            OrderQty,
            UnitPrice,
            LineTotal,
            ModifiedDate AT TIME ZONE 'America/Bogota' AT TIME ZONE 'UTC' as ModifiedDate
        FROM synthetic_sales_details_5
        ORDER BY
            UnitPrice DESC,
            OrderQty DESC,
            ModifiedDate ASC,
            SalesOrderID ASC
        LIMIT 50000;
        """,
        'sql_clickhouse': """
        SELECT
            SalesOrderID,
            ProductID,
            OrderQty,
            UnitPrice,
            LineTotal,
            toTimeZone(ModifiedDate, 'America/Bogota') as ModifiedDate
        FROM synthetic_sales_details_5
        ORDER BY
            UnitPrice DESC,
            OrderQty DESC,
            ModifiedDate ASC,
            SalesOrderID ASC
        LIMIT 50000;
        """
    },

    # ==================== CONSULTAS COMPLEJAS ====================
    'complejo_1_window_functions': {
        'category': 'complejo',
        'name': 'Análisis de tendencias con Window Functions',
        'description': 'Window functions para análisis temporal comparativo',
        'sql_postgres': """
        SELECT
            año,
            mes,
            ventas_mensuales,
            LAG(ventas_mensuales, 1) OVER (ORDER BY año, mes) as ventas_mes_anterior,
            LAG(ventas_mensuales, 12) OVER (ORDER BY año, mes) as ventas_mismo_mes_año_anterior,
            ventas_mensuales - LAG(ventas_mensuales, 1) OVER (ORDER BY año, mes) as diferencia_mensual
        FROM (
            SELECT
                EXTRACT(YEAR FROM (ModifiedDate AT TIME ZONE 'America/Bogota' AT TIME ZONE 'UTC')) as año,
                EXTRACT(MONTH FROM (ModifiedDate AT TIME ZONE 'America/Bogota' AT TIME ZONE 'UTC')) as mes,
                SUM(LineTotal) as ventas_mensuales
            FROM synthetic_sales_details_5
            GROUP BY
                EXTRACT(YEAR FROM (ModifiedDate AT TIME ZONE 'America/Bogota' AT TIME ZONE 'UTC')),
                EXTRACT(MONTH FROM (ModifiedDate AT TIME ZONE 'America/Bogota' AT TIME ZONE 'UTC'))
        ) ventas_por_mes
        ORDER BY año, mes;
        """,
        'sql_clickhouse': """
        SELECT
            anio,
            mes,
            ventas_mensuales,
            lagInFrame(ventas_mensuales, 1) OVER (ORDER BY anio, mes) as ventas_mes_anterior,
            lagInFrame(ventas_mensuales, 12) OVER (ORDER BY anio, mes) as ventas_mismo_mes_anio_anterior,
            ventas_mensuales - lagInFrame(ventas_mensuales, 1) OVER (ORDER BY anio, mes) as diferencia_mensual
        FROM (
            SELECT
                toYear(toTimeZone(ModifiedDate, 'America/Bogota')) as anio,
                toMonth(toTimeZone(ModifiedDate, 'America/Bogota')) as mes,
                SUM(LineTotal) as ventas_mensuales
            FROM synthetic_sales_details_5
            GROUP BY
                toYear(toTimeZone(ModifiedDate, 'America/Bogota')),
                toMonth(toTimeZone(ModifiedDate, 'America/Bogota'))
        ) ventas_por_mes
        ORDER BY anio, mes
        """
    },

    'complejo_2_percentiles': {
        'category': 'complejo',
        'name': 'Análisis estadístico con percentiles',
        'description': 'Funciones estadísticas avanzadas por producto',
        'sql_postgres': """
        WITH estadisticas_producto AS (
            SELECT
                ProductID,
                COUNT(*) as total_transacciones,
                MIN(UnitPrice) as precio_minimo,
                MAX(UnitPrice) as precio_maximo,
                AVG(UnitPrice) as precio_promedio,
                STDDEV(UnitPrice) as desviacion_precio,
                PERCENTILE_CONT(0.25) WITHIN GROUP (ORDER BY UnitPrice) as q1_precio,
                PERCENTILE_CONT(0.5) WITHIN GROUP (ORDER BY UnitPrice) as mediana_precio,
                PERCENTILE_CONT(0.75) WITHIN GROUP (ORDER BY UnitPrice) as q3_precio,
                SUM(LineTotal) as ingresos_totales
            FROM synthetic_sales_details_5
            GROUP BY ProductID
            HAVING COUNT(*) >= 50
        )
        SELECT
            ProductID,
            total_transacciones,
            precio_promedio,
            mediana_precio,
            desviacion_precio,
            q3_precio - q1_precio as rango_intercuartil,
            ingresos_totales
        FROM estadisticas_producto
        WHERE precio_promedio > 100
        ORDER BY ingresos_totales DESC
        LIMIT 100;
        """,
        'sql_clickhouse': """
        WITH estadisticas_producto AS (
            SELECT
                ProductID,
                COUNT(*) as total_transacciones,
                MIN(UnitPrice) as precio_minimo,
                MAX(UnitPrice) as precio_maximo,
                AVG(UnitPrice) as precio_promedio,
                stddevPop(UnitPrice) as desviacion_precio,
                quantile(0.25)(UnitPrice) as q1_precio,
                quantile(0.5)(UnitPrice) as mediana_precio,
                quantile(0.75)(UnitPrice) as q3_precio,
                SUM(LineTotal) as ingresos_totales
            FROM synthetic_sales_details_5
            GROUP BY ProductID
            HAVING COUNT(*) >= 50
        )
        SELECT
            ProductID,
            total_transacciones,
            precio_promedio,
            mediana_precio,
            desviacion_precio,
            q3_precio - q1_precio as rango_intercuartil,
            ingresos_totales
        FROM estadisticas_producto
        WHERE precio_promedio > 100
        ORDER BY ingresos_totales DESC
        LIMIT 100
        """
    },

    'complejo_3_ranking_multicriterio': {
        'category': 'complejo',
        'name': 'Ranking multi-criterio con CTEs',
        'description': 'Múltiples CTEs con funciones de ranking',
        'sql_postgres': """
        WITH metricas_producto AS (
            SELECT
                ProductID,
                SUM(OrderQty) as cantidad_total,
                SUM(LineTotal) as ingresos_totales,
                COUNT(DISTINCT SalesOrderID) as ordenes_unicas,
                AVG(UnitPrice) as precio_promedio
            FROM synthetic_sales_details_5
            GROUP BY ProductID
        ),
        rankings AS (
            SELECT
                ProductID,
                cantidad_total,
                ingresos_totales,
                ordenes_unicas,
                precio_promedio,
                ROW_NUMBER() OVER (ORDER BY cantidad_total DESC) as rank_cantidad,
                ROW_NUMBER() OVER (ORDER BY ingresos_totales DESC) as rank_ingresos,
                ROW_NUMBER() OVER (ORDER BY ordenes_unicas DESC) as rank_popularidad
            FROM metricas_producto
            WHERE cantidad_total > 0 AND ingresos_totales > 0
        )
        SELECT
            ProductID,
            cantidad_total,
            ingresos_totales,
            ordenes_unicas,
            precio_promedio,
            rank_cantidad,
            rank_ingresos,
            rank_popularidad,
            (rank_cantidad + rank_ingresos + rank_popularidad) / 3.0 as score_promedio
        FROM rankings
        WHERE rank_cantidad <= 50 OR rank_ingresos <= 50 OR rank_popularidad <= 50
        ORDER BY score_promedio ASC
        LIMIT 100;
        """,
        'sql_clickhouse': """
        WITH metricas_producto AS (
            SELECT
                ProductID,
                SUM(OrderQty) as cantidad_total,
                SUM(LineTotal) as ingresos_totales,
                COUNT(DISTINCT SalesOrderID) as ordenes_unicas,
                AVG(UnitPrice) as precio_promedio
            FROM synthetic_sales_details_5
            GROUP BY ProductID
        ),
        rankings AS (
            SELECT
                ProductID,
                cantidad_total,
                ingresos_totales,
                ordenes_unicas,
                precio_promedio,
                row_number() OVER (ORDER BY cantidad_total DESC) as rank_cantidad,
                row_number() OVER (ORDER BY ingresos_totales DESC) as rank_ingresos,
                row_number() OVER (ORDER BY ordenes_unicas DESC) as rank_popularidad
            FROM metricas_producto
            WHERE cantidad_total > 0 AND ingresos_totales > 0
        )
        SELECT
            ProductID,
            cantidad_total,
            ingresos_totales,
            ordenes_unicas,
            precio_promedio,
            rank_cantidad,
            rank_ingresos,
            rank_popularidad,
            (rank_cantidad + rank_ingresos + rank_popularidad) / 3.0 as score_promedio
        FROM rankings
        WHERE rank_cantidad <= 50 OR rank_ingresos <= 50 OR rank_popularidad <= 50
        ORDER BY score_promedio ASC
        LIMIT 100
        """
    },

    'complejo_4_agregacion_completa': {
        'category': 'complejo',
        'name': 'Agregación completa con múltiples métricas',
        'description': 'Procesar todos los registros con múltiples funciones de agregación',
        'sql_postgres': """
        SELECT
            COUNT(*) as total_registros,
            COUNT(DISTINCT SalesOrderID) as ordenes_unicas,
            COUNT(DISTINCT ProductID) as productos_unicos,
            SUM(LineTotal) as ingresos_totales,
            SUM(OrderQty) as unidades_vendidas,
            AVG(UnitPrice) as precio_promedio,
            AVG(UnitPriceDiscount) as descuento_promedio,
            MIN(ModifiedDate AT TIME ZONE 'America/Bogota' AT TIME ZONE 'UTC') as fecha_inicio,
            MAX(ModifiedDate AT TIME ZONE 'America/Bogota' AT TIME ZONE 'UTC') as fecha_fin,
            SUM(LineTotal) / NULLIF(COUNT(DISTINCT SalesOrderID), 0) as ticket_promedio,
            SUM(LineTotal) / NULLIF(SUM(OrderQty), 0) as ingreso_por_unidad
        FROM synthetic_sales_details_5;
        """,
        'sql_clickhouse': """
        SELECT
            COUNT(*) as total_registros,
            COUNT(DISTINCT SalesOrderID) as ordenes_unicas,
            COUNT(DISTINCT ProductID) as productos_unicos,
            SUM(LineTotal) as ingresos_totales,
            SUM(OrderQty) as unidades_vendidas,
            AVG(UnitPrice) as precio_promedio,
            AVG(UnitPriceDiscount) as descuento_promedio,
            MIN(toTimeZone(ModifiedDate, 'America/Bogota')) as fecha_inicio,
            MAX(toTimeZone(ModifiedDate, 'America/Bogota')) as fecha_fin,
            SUM(LineTotal) / if(COUNT(DISTINCT SalesOrderID) = 0, 1, COUNT(DISTINCT SalesOrderID)) as ticket_promedio,
            SUM(LineTotal) / if(SUM(OrderQty) = 0, 1, SUM(OrderQty)) as ingreso_por_unidad
        FROM synthetic_sales_details_5
        """
    },

    'complejo_5_agregacion_producto': {
        'category': 'complejo',
        'name': 'Agregación por producto con filtros complejos',
        'description': 'Agrupación masiva con múltiples condiciones',
        'sql': """
        SELECT
            ProductID,
            COUNT(*) as total_ventas,
            COUNT(DISTINCT SalesOrderID) as ordenes_distintas,
            SUM(OrderQty) as cantidad_total,
            SUM(LineTotal) as ingresos_totales,
            AVG(UnitPrice) as precio_promedio,
            MIN(UnitPrice) as precio_minimo,
            MAX(UnitPrice) as precio_maximo,
            SUM(CASE WHEN UnitPriceDiscount > 0 THEN 1 ELSE 0 END) as ventas_con_descuento,
            SUM(CASE WHEN OrderQty > 5 THEN 1 ELSE 0 END) as ordenes_grandes,
            AVG(CASE WHEN UnitPriceDiscount > 0 THEN UnitPriceDiscount ELSE 0 END) as descuento_promedio_aplicado
        FROM synthetic_sales_details_5
        GROUP BY ProductID
        HAVING SUM(LineTotal) > 1000
        ORDER BY ingresos_totales DESC;
        """
    },

    'complejo_6_agregacion_temporal': {
        'category': 'complejo',
        'name': 'Agregación temporal con múltiples niveles',
        'description': 'Agrupación temporal anidada con agregaciones',
        'sql_postgres': """
        SELECT
            EXTRACT(YEAR FROM (ModifiedDate AT TIME ZONE 'America/Bogota' AT TIME ZONE 'UTC')) as año,
            EXTRACT(QUARTER FROM (ModifiedDate AT TIME ZONE 'America/Bogota' AT TIME ZONE 'UTC')) as trimestre,
            EXTRACT(MONTH FROM (ModifiedDate AT TIME ZONE 'America/Bogota' AT TIME ZONE 'UTC')) as mes,
            COUNT(*) as total_transacciones,
            COUNT(DISTINCT SalesOrderID) as ordenes_unicas,
            COUNT(DISTINCT ProductID) as productos_vendidos,
            SUM(OrderQty) as unidades_totales,
            SUM(LineTotal) as ingresos_totales,
            AVG(LineTotal) as ticket_promedio,
            MAX(LineTotal) as venta_maxima,
            SUM(LineTotal) / NULLIF(SUM(OrderQty), 0) as precio_efectivo_por_unidad
        FROM synthetic_sales_details_5
        GROUP BY
            EXTRACT(YEAR FROM (ModifiedDate AT TIME ZONE 'America/Bogota' AT TIME ZONE 'UTC')),
            EXTRACT(QUARTER FROM (ModifiedDate AT TIME ZONE 'America/Bogota' AT TIME ZONE 'UTC')),
            EXTRACT(MONTH FROM (ModifiedDate AT TIME ZONE 'America/Bogota' AT TIME ZONE 'UTC'))
        ORDER BY año, trimestre, mes;
        """,
        'sql_clickhouse': """
        SELECT
            toYear(toTimeZone(ModifiedDate, 'America/Bogota')) as anio,
            toQuarter(toTimeZone(ModifiedDate, 'America/Bogota')) as trimestre,
            toMonth(toTimeZone(ModifiedDate, 'America/Bogota')) as mes,
            COUNT(*) as total_transacciones,
            COUNT(DISTINCT SalesOrderID) as ordenes_unicas,
            COUNT(DISTINCT ProductID) as productos_vendidos,
            SUM(OrderQty) as unidades_totales,
            SUM(LineTotal) as ingresos_totales,
            AVG(LineTotal) as ticket_promedio,
            MAX(LineTotal) as venta_maxima,
            SUM(LineTotal) / if(SUM(OrderQty) = 0, 1, SUM(OrderQty)) as precio_efectivo_por_unidad
        FROM synthetic_sales_details_5
        GROUP BY
            toYear(toTimeZone(ModifiedDate, 'America/Bogota')),
            toQuarter(toTimeZone(ModifiedDate, 'America/Bogota')),
            toMonth(toTimeZone(ModifiedDate, 'America/Bogota'))
        ORDER BY anio, trimestre, mes
        """
    },

    'complejo_7_agrupamiento_multiple': {
        'category': 'complejo',
        'name': 'Agregación con agrupamiento múltiple',
        'description': 'Subtotales por múltiples dimensiones',
        'sql': """
        SELECT
            ProductID,
            CASE
                WHEN UnitPrice < 500 THEN 'Económico'
                WHEN UnitPrice < 1500 THEN 'Medio'
                ELSE 'Premium'
            END as segmento_precio,
            CASE
                WHEN OrderQty <= 2 THEN 'Pequenia'
                WHEN OrderQty <= 5 THEN 'Media'
                ELSE 'Grande'
            END as tamanio_orden,
            COUNT(*) as total_transacciones,
            SUM(LineTotal) as ingresos_totales,
            AVG(LineTotal) as ticket_promedio,
            SUM(OrderQty) as unidades_vendidas
        FROM synthetic_sales_details_5
        GROUP BY
            ProductID,
            CASE
                WHEN UnitPrice < 500 THEN 'Económico'
                WHEN UnitPrice < 1500 THEN 'Medio'
                ELSE 'Premium'
            END,
            CASE
                WHEN OrderQty <= 2 THEN 'Pequenia'
                WHEN OrderQty <= 5 THEN 'Media'
                ELSE 'Grande'
            END
        ORDER BY ingresos_totales DESC
        LIMIT 1000;
        """
    },

    'complejo_8_self_join': {
        'category': 'complejo',
        'name': 'Análisis de secuencias temporales con self-join',
        'description': 'Comparar ventas del mismo producto en diferentes periodos',
        'sql_postgres': """
        SELECT
            a.ProductID,
            COUNT(DISTINCT a.SalesOrderID) as ordenes_primer_anio,
            COUNT(DISTINCT b.SalesOrderID) as ordenes_segundo_anio,
            SUM(a.LineTotal) as ingresos_primer_anio,
            SUM(b.LineTotal) as ingresos_segundo_anio,
            (SUM(b.LineTotal) - SUM(a.LineTotal)) / NULLIF(SUM(a.LineTotal), 0) * 100 as crecimiento_porcentual
        FROM synthetic_sales_details_5 a
        INNER JOIN synthetic_sales_details_5 b
            ON a.ProductID = b.ProductID
        WHERE (a.ModifiedDate AT TIME ZONE 'America/Bogota' AT TIME ZONE 'UTC') < '2024-01-01'
            AND (b.ModifiedDate AT TIME ZONE 'America/Bogota' AT TIME ZONE 'UTC') >= '2024-01-01'
        GROUP BY a.ProductID
        HAVING COUNT(DISTINCT a.SalesOrderID) >= 10
            AND COUNT(DISTINCT b.SalesOrderID) >= 10
        ORDER BY crecimiento_porcentual DESC
        LIMIT 100;
        """,
        'sql_clickhouse': """
        SELECT
            a.ProductID,
            COUNT(DISTINCT a.SalesOrderID) as ordenes_primer_anio,
            COUNT(DISTINCT b.SalesOrderID) as ordenes_segundo_anio,
            SUM(a.LineTotal) as ingresos_primer_anio,
            SUM(b.LineTotal) as ingresos_segundo_anio,
            (SUM(b.LineTotal) - SUM(a.LineTotal)) / if(SUM(a.LineTotal) = 0, 1, SUM(a.LineTotal)) * 100 as crecimiento_porcentual
        FROM synthetic_sales_details_5 a
        INNER JOIN synthetic_sales_details_5 b
            ON a.ProductID = b.ProductID
        WHERE toTimeZone(a.ModifiedDate, 'America/Bogota') < '2024-01-01'
            AND toTimeZone(b.ModifiedDate, 'America/Bogota') >= '2024-01-01'
        GROUP BY a.ProductID
        HAVING COUNT(DISTINCT a.SalesOrderID) >= 10
            AND COUNT(DISTINCT b.SalesOrderID) >= 10
        ORDER BY crecimiento_porcentual DESC
        LIMIT 100
        """
    },

    'complejo_9_percentiles_precio': {
        'category': 'complejo',
        'name': 'Análisis de distribución por percentiles de precio',
        'description': 'Agrupar transacciones por rangos de precio basados en percentiles',
        'sql': """
        WITH rangos_precio AS (
            SELECT
                SalesOrderDetailID,
                ProductID,
                UnitPrice,
                LineTotal,
                OrderQty,
                CASE
                    WHEN UnitPrice <= 100 THEN 'Q1 (0-25%)'
                    WHEN UnitPrice <= 300 THEN 'Q2 (25-50%)'
                    WHEN UnitPrice <= 700 THEN 'Q3 (50-75%)'
                    ELSE 'Q4 (75-100%)'
                END as cuartil_precio
            FROM synthetic_sales_details_5
        )
        SELECT
            cuartil_precio,
            COUNT(*) as total_transacciones,
            COUNT(DISTINCT ProductID) as productos_unicos,
            SUM(LineTotal) as ingresos_totales,
            AVG(LineTotal) as ticket_promedio,
            SUM(OrderQty) as unidades_vendidas,
            AVG(UnitPrice) as precio_promedio,
            MIN(UnitPrice) as precio_minimo,
            MAX(UnitPrice) as precio_maximo,
            SUM(LineTotal) * 100.0 / SUM(SUM(LineTotal)) OVER () as porcentaje_ingresos
        FROM rangos_precio
        GROUP BY cuartil_precio
        ORDER BY cuartil_precio;
        """
    },

    'complejo_10_condiciones_anidadas': {
        'category': 'complejo',
        'name': 'Análisis de ventas con múltiples condiciones anidadas',
        'description': 'Filtrado complejo antes de agregación',
        'sql_postgres': """
        SELECT
            ProductID,
            COUNT(*) as total_ventas,
            SUM(LineTotal) as ingresos_totales,
            AVG(UnitPrice) as precio_promedio,
            SUM(OrderQty) as cantidad_total,
            SUM(CASE
                WHEN UnitPriceDiscount > 0.1 THEN LineTotal
                ELSE 0
            END) as ingresos_con_descuento_alto,
            COUNT(CASE
                WHEN OrderQty >= 5 AND UnitPrice > 500 THEN 1
                ELSE NULL
            END) as ventas_premium_volumen,
            AVG(CASE
                WHEN UnitPriceDiscount = 0 THEN UnitPrice
                ELSE NULL
            END) as precio_sin_descuento
        FROM synthetic_sales_details_5
        WHERE (UnitPrice > 100 OR OrderQty > 3)
            AND (ModifiedDate AT TIME ZONE 'America/Bogota' AT TIME ZONE 'UTC') >= '2023-01-01'
        GROUP BY ProductID
        HAVING SUM(LineTotal) > 5000
            AND COUNT(*) > 50
            AND AVG(UnitPrice) > 200
        ORDER BY ingresos_totales DESC
        LIMIT 200;
        """,
        'sql_clickhouse': """
        SELECT
            ProductID,
            COUNT(*) as total_ventas,
            SUM(LineTotal) as ingresos_totales,
            AVG(UnitPrice) as precio_promedio,
            SUM(OrderQty) as cantidad_total,
            sumIf(LineTotal, UnitPriceDiscount > 0.1) as ingresos_con_descuento_alto,
            countIf(OrderQty >= 5 AND UnitPrice > 500) as ventas_premium_volumen,
            avgIf(UnitPrice, UnitPriceDiscount = 0) as precio_sin_descuento
        FROM synthetic_sales_details_5
        WHERE (UnitPrice > 100 OR OrderQty > 3)
            AND toTimeZone(ModifiedDate, 'America/Bogota') >= '2023-01-01'
        GROUP BY ProductID
        HAVING SUM(LineTotal) > 5000
            AND COUNT(*) > 50
            AND AVG(UnitPrice) > 200
        ORDER BY ingresos_totales DESC
        LIMIT 200;
        """
    },

    'complejo_11_tendencias_temporales': {
        'category': 'complejo',
        'name': 'Agregación temporal con análisis de tendencias',
        'description': 'Ventas diarias con comparaciones móviles',
        'sql_postgres': """
        WITH ventas_diarias AS (
            SELECT
                DATE(ModifiedDate AT TIME ZONE 'America/Bogota' AT TIME ZONE 'UTC') as fecha,
                COUNT(*) as transacciones,
                SUM(LineTotal) as ingresos,
                COUNT(DISTINCT ProductID) as productos_vendidos,
                COUNT(DISTINCT SalesOrderID) as ordenes
            FROM synthetic_sales_details_5
            GROUP BY DATE(ModifiedDate AT TIME ZONE 'America/Bogota' AT TIME ZONE 'UTC')
        )
        SELECT
            fecha,
            transacciones,
            ingresos,
            productos_vendidos,
            ordenes,
            AVG(ingresos) OVER (
                ORDER BY fecha
                ROWS BETWEEN 6 PRECEDING AND CURRENT ROW
            ) as promedio_movil_7dias,
            AVG(transacciones) OVER (
                ORDER BY fecha
                ROWS BETWEEN 29 PRECEDING AND CURRENT ROW
            ) as promedio_movil_30dias,
            ingresos - LAG(ingresos, 1) OVER (ORDER BY fecha) as cambio_dia_anterior
        FROM ventas_diarias
        ORDER BY fecha;
        """,
        'sql_clickhouse': """
        WITH ventas_diarias AS (
            SELECT
                toDate(toTimeZone(ModifiedDate, 'America/Bogota')) as fecha,
                COUNT(*) as transacciones,
                SUM(LineTotal) as ingresos,
                COUNT(DISTINCT ProductID) as productos_vendidos,
                COUNT(DISTINCT SalesOrderID) as ordenes
            FROM synthetic_sales_details_5
            GROUP BY toDate(toTimeZone(ModifiedDate, 'America/Bogota'))
        )
        SELECT
            fecha,
            transacciones,
            ingresos,
            productos_vendidos,
            ordenes,
            avg(ingresos) OVER (
                ORDER BY fecha
                ROWS BETWEEN 6 PRECEDING AND CURRENT ROW
            ) as promedio_movil_7dias,
            avg(transacciones) OVER (
                ORDER BY fecha
                ROWS BETWEEN 29 PRECEDING AND CURRENT ROW
            ) as promedio_movil_30dias,
            ingresos - lagInFrame(ingresos, 1) OVER (ORDER BY fecha) as cambio_dia_anterior
        FROM ventas_diarias
        ORDER BY fecha
        """
    },

    'complejo_12_concentracion_ventas': {
        'category': 'complejo',
        'name': 'Análisis de concentración de ventas',
        'description': 'Identificar productos que generan el 80% de ingresos',
        'sql': """
        WITH ingresos_producto AS (
            SELECT
                ProductID,
                SUM(LineTotal) as ingresos_totales,
                SUM(OrderQty) as cantidad_total,
                COUNT(*) as num_transacciones
            FROM synthetic_sales_details_5
            GROUP BY ProductID
        ),
        ingresos_acumulados AS (
            SELECT
                ProductID,
                ingresos_totales,
                cantidad_total,
                num_transacciones,
                SUM(ingresos_totales) OVER (ORDER BY ingresos_totales DESC) as ingresos_acumulados,
                SUM(SUM(ingresos_totales)) OVER () as ingresos_totales_global
            FROM ingresos_producto
            GROUP BY ProductID, ingresos_totales, cantidad_total, num_transacciones
        )
        SELECT
            ProductID,
            ingresos_totales,
            cantidad_total,
            num_transacciones,
            ingresos_acumulados,
            (ingresos_acumulados * 100.0 / ingresos_totales_global) as porcentaje_acumulado,
            CASE
                WHEN (ingresos_acumulados * 100.0 / ingresos_totales_global) <= 80 THEN 'Top 80%'
                WHEN (ingresos_acumulados * 100.0 / ingresos_totales_global) <= 95 THEN 'Medio 15%'
                ELSE 'Bajo 5%'
            END as categoria_pareto
        FROM ingresos_acumulados
        ORDER BY ingresos_totales DESC;
        """
    },
}


def get_query_by_id(query_id: str):
    """Obtiene una consulta por id"""
    return QUERIES.get(query_id)


def get_queries_by_category(category: str):
    """Obtiene todas las consultas de una categoría"""
    return {
        query_id: query_info
        for query_id, query_info in QUERIES.items()
        if query_info['category'] == category
    }


def get_all_query_ids():
    """Obtiene lista de todos los IDs de consultas"""
    return list(QUERIES.keys())


def get_query_sql(query_id: str, database: str):
    """Obtiene el SQL apropiado para una consulta y base de datos"""
    query = QUERIES.get(query_id)
    if not query:
        return None

    sql_key = f'sql_{database}'
    if sql_key in query:
        return query[sql_key]

    return query.get('sql')


def get_query_info():
    """Obtiene informacion de todas las consultas"""
    return [
        {
            'id': query_id,
            'name': query_info['name'],
            'category': query_info['category'],
            'description': query_info['description']
        }
        for query_id, query_info in QUERIES.items()
    ]
