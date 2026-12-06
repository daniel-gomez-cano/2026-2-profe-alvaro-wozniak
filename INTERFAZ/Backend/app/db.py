import logging
from .config import settings

log = logging.getLogger("bananin.db")
_pool = None


def _get_pool():
    global _pool
    if _pool is None:
        from psycopg.rows import dict_row
        from psycopg_pool import ConnectionPool
        _pool = ConnectionPool(
            conninfo=f"host={settings.db_host} port={settings.db_port} dbname={settings.db_name} "
                     f"user={settings.db_username} password={settings.db_password} connect_timeout=5",
            min_size=1, max_size=4, open=True, timeout=8,
            # Defensa extra: aunque el rol tuviera permisos de escritura, esta sesion no escribe
            kwargs={"row_factory": dict_row, "options": "-c default_transaction_read_only=on -c statement_timeout=20000"},
        )
    return _pool


def consultar(sql: str, params: dict) -> list[dict]:
    with _get_pool().connection() as con:
        return con.execute(sql, params).fetchall()


def hay_conexion() -> bool:
    try:
        consultar("SELECT 1 AS ok", {})
        return True
    except Exception:
        log.exception("Sin conexion a la base de datos")
        return False
