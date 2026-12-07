"""Estado propio del backend en SQLite (la base de sensores es de solo lectura):
decisiones ya calculadas, registro de llamadas al LLM (RNF18) y mediciones del botón «Medir banano»."""
import json
import sqlite3
from contextlib import closing
from datetime import datetime, timezone

from .config import settings


def _con() -> sqlite3.Connection:
    settings.estado_dir.mkdir(parents=True, exist_ok=True)
    con = sqlite3.connect(settings.estado_dir / "estado.db", timeout=10)
    con.row_factory = sqlite3.Row
    con.execute("CREATE TABLE IF NOT EXISTS decisiones (sesion_id TEXT PRIMARY KEY, payload TEXT NOT NULL, creada TEXT NOT NULL)")
    con.execute("""CREATE TABLE IF NOT EXISTS llamadas_llm (
        id INTEGER PRIMARY KEY AUTOINCREMENT, fecha TEXT NOT NULL, tipo TEXT NOT NULL, modelo TEXT NOT NULL,
        tokens_entrada INTEGER, tokens_salida INTEGER, ok INTEGER NOT NULL, error TEXT, latencia_ms INTEGER)""")
    columnas = {f["name"] for f in con.execute("PRAGMA table_info(llamadas_llm)")}
    if "latencia_ms" not in columnas:  # bases creadas por la versión anterior
        con.execute("ALTER TABLE llamadas_llm ADD COLUMN latencia_ms INTEGER")
    con.execute("""CREATE TABLE IF NOT EXISTS mediciones (
        id INTEGER PRIMARY KEY AUTOINCREMENT, banano TEXT NOT NULL, device_id TEXT,
        desde REAL NOT NULL, hasta REAL NOT NULL, fila_sim TEXT)""")
    return con


def leer_decision(sesion_id: str) -> dict | None:
    with closing(_con()) as con:
        fila = con.execute("SELECT payload FROM decisiones WHERE sesion_id = ?", (sesion_id,)).fetchone()
    return json.loads(fila[0]) if fila else None


def guardar_decision(sesion_id: str, decision: dict) -> None:
    with closing(_con()) as con, con:
        con.execute("INSERT OR REPLACE INTO decisiones VALUES (?, ?, ?)",
                    (sesion_id, json.dumps(decision, ensure_ascii=False), datetime.now(timezone.utc).isoformat()))


def registrar_llamada(tipo: str, modelo: str, tok_in: int, tok_out: int, ok: bool, error: str | None = None,
                      latencia_ms: int | None = None) -> None:
    with closing(_con()) as con, con:
        con.execute("INSERT INTO llamadas_llm (fecha, tipo, modelo, tokens_entrada, tokens_salida, ok, error, latencia_ms) "
                    "VALUES (?,?,?,?,?,?,?,?)",
                    (datetime.now(timezone.utc).isoformat(), tipo, modelo, tok_in, tok_out, int(ok), error, latencia_ms))


def uso_llm() -> dict:
    with closing(_con()) as con:
        n, e, s, f = con.execute("SELECT COUNT(*), COALESCE(SUM(tokens_entrada),0), COALESCE(SUM(tokens_salida),0), "
                                 "COALESCE(SUM(1 - ok),0) FROM llamadas_llm").fetchone()
    return {"llamadas": n, "fallidas": f, "tokens_entrada": e, "tokens_salida": s}


def guardar_medicion(banano: str, device_id: str | None, desde: float, hasta: float, fila_sim: str | None = None) -> None:
    with closing(_con()) as con, con:
        con.execute("INSERT INTO mediciones (banano, device_id, desde, hasta, fila_sim) VALUES (?,?,?,?,?)",
                    (banano, device_id, desde, hasta, fila_sim))


def mediciones() -> list[dict]:
    """desde y hasta en segundos Unix."""
    with closing(_con()) as con:
        return [dict(f) for f in con.execute("SELECT * FROM mediciones ORDER BY desde")]
