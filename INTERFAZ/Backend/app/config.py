import os
from dataclasses import dataclass
from pathlib import Path

try:
    from dotenv import load_dotenv
    load_dotenv()
except ImportError:  # sin python-dotenv se usan las variables del entorno
    pass

RAIZ = Path(__file__).resolve().parent.parent


def _e(nombre: str, defecto: str = "") -> str:
    return os.environ.get(nombre, defecto)


@dataclass(frozen=True)
class Settings:
    db_host: str = _e("DB_HOST", "localhost")
    db_port: int = int(_e("DB_PORT", "5433"))
    db_name: str = _e("DB_NAME", "iot_data_db")
    db_username: str = _e("DB_USERNAME", "api_lectura")
    db_password: str = _e("DB_PASSWORD")
    # Divisor para pasar unix_time a segundos
    divisor_tiempo: int = 1000 if _e("UNIX_TIME_UNIT", "s").lower() == "ms" else 1
    dias_historial: int = int(_e("DIAS_HISTORIAL", "30"))
    sesion_gap_seg: int = int(_e("SESION_GAP_SEG", "600"))
    min_tomas: int = int(_e("MIN_TOMAS_SESION", "5"))
    cov_variable: str = _e("COV_VARIABLE", "mq135_ratio")
    cache_seg: int = int(_e("CACHE_SEG", "10"))
    cors_origins: tuple = tuple(o.strip() for o in _e("CORS_ORIGINS", "http://localhost:5173").split(",") if o.strip())
    api_key_llm: str = _e("ANTHROPIC_API_KEY")
    llm_modelo: str = _e("LLM_MODEL", "claude-haiku-5-5")
    modelo_path: str = _e("MODELO_PATH")
    estado_dir: Path = Path(_e("ESTADO_DIR", str(RAIZ / "estado")))
    tabla_path: Path = Path(_e("TABLA_PATH", str(RAIZ / "datos" / "tabla_contexto.json")))
    bananos_path: Path = Path(_e("BANANOS_PATH", str(RAIZ / "datos" / "bananos.json")))


settings = Settings()
