"""SQL de lectura. Las tomas se agrupan en la base de datos para no transferir millones de filas crudas.
Esquema esperado (el que crea el receiver): data(device_id, variable_id, unix_time, variable_value), measurement(id, name)."""

_TOMAS = """
WITH tomas AS (
  SELECT d.device_id,
         d.unix_time AS t,
         MAX(d.variable_value) FILTER (WHERE m.name = 'tcs_r') AS r,
         MAX(d.variable_value) FILTER (WHERE m.name = 'tcs_g') AS g,
         MAX(d.variable_value) FILTER (WHERE m.name = 'tcs_b') AS b,
         MAX(d.variable_value) FILTER (WHERE m.name = 'tcs_c') AS c,
         MAX(d.variable_value) FILTER (WHERE m.name = %(cov_var)s) AS cov
  FROM data d
  JOIN measurement m ON m.id = d.variable_id
  WHERE {filtro}
    AND m.name IN ('tcs_r', 'tcs_g', 'tcs_b', 'tcs_c', %(cov_var)s)
  GROUP BY d.device_id, d.unix_time
),
completas AS (
  -- una toma solo cuenta si trae color y COV (ambos sensores)
  SELECT * FROM tomas
  WHERE r IS NOT NULL AND g IS NOT NULL AND b IS NOT NULL AND c IS NOT NULL AND cov IS NOT NULL
)"""

# Parámetros: desde, gap, maxdur, min_tomas (en unidades de unix_time) y cov_var.
# Sesión nueva si hay una pausa mayor que gap o si cambia la ventana de maxdur
# (la ESP32 envía cada 10 s sin parar; sin el corte todo quedaría en una sola sesión).
SQL_SESIONES = _TOMAS.format(filtro="d.unix_time >= %(desde)s") + """,
marcadas AS (
  SELECT *,
         CASE WHEN LAG(t) OVER w IS NULL OR t - LAG(t) OVER w > %(gap)s
                   OR FLOOR(t / %(maxdur)s) <> FLOOR(LAG(t) OVER w / %(maxdur)s) THEN 1 ELSE 0 END AS nueva
  FROM completas
  WINDOW w AS (PARTITION BY device_id ORDER BY t)
),
numeradas AS (
  SELECT *, SUM(nueva) OVER (PARTITION BY device_id ORDER BY t) AS sesion FROM marcadas
)
SELECT device_id::text AS device_id,
       sesion,
       MIN(t) AS t0, MAX(t) AS t1, COUNT(*) AS tomas,
       AVG(r) AS r, AVG(g) AS g, AVG(b) AS b, AVG(c) AS c, AVG(cov) AS cov
FROM numeradas
GROUP BY device_id, sesion
HAVING COUNT(*) >= %(min_tomas)s
ORDER BY device_id, MIN(t)
"""

# Una medición del botón «Medir banano»: promedio de las tomas de un dispositivo entre desde y hasta.
SQL_MEDICION = _TOMAS.format(filtro="d.device_id::text = %(device)s AND d.unix_time BETWEEN %(desde)s AND %(hasta)s") + """
SELECT COUNT(*) AS tomas, MIN(t) AS t0, AVG(r) AS r, AVG(g) AS g, AVG(b) AS b, AVG(c) AS c, AVG(cov) AS cov
FROM completas
"""

SQL_ULTIMO_DISPOSITIVO = "SELECT device_id::text AS device_id FROM data ORDER BY unix_time DESC LIMIT 1"
