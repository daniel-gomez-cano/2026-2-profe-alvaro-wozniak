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
    # De dónde salen las lecturas: "base" (TimescaleDB) o "simulada" (lecturas reales del dataset, sin base)
    fuente_datos: str = _e("FUENTE_DATOS", "base").lower()
    sim_dataset_path: Path = Path(_e("SIM_DATASET", str(RAIZ / "datos" / "dataset_simulacion.csv")))

    db_host: str = _e("DB_HOST", "localhost")
    db_port: int = int(_e("DB_PORT", "5433"))
    db_name: str = _e("DB_NAME", "iot_data_db")
    db_username: str = _e("DB_USERNAME", "api_lectura")
    db_password: str = _e("DB_PASSWORD")
    # Divisor para pasar unix_time a segundos. El receiver guarda milisegundos.
    divisor_tiempo: int = 1000 if _e("UNIX_TIME_UNIT", "ms").lower() == "ms" else 1
    dias_historial: int = int(_e("DIAS_HISTORIAL", "30"))
    sesion_gap_seg: int = int(_e("SESION_GAP_SEG", "600"))
    # Corta las sesiones largas: la ESP32 envía cada 10 s sin pausa
    sesion_max_seg: int = int(_e("SESION_MAX_SEG", "300"))
    max_sesiones: int = int(_e("MAX_SESIONES", "100"))
    min_tomas: int = int(_e("MIN_TOMAS_SESION", "5"))
    # Botón «Medir banano»: segundos de lecturas que se toman y mínimo de tomas válidas
    medicion_seg: int = int(_e("MEDICION_SEG", "60"))
    medicion_min_tomas: int = int(_e("MEDICION_MIN_TOMAS", "3"))
    cov_variable: str = _e("COV_VARIABLE", "mq135_ratio")
    cache_seg: int = int(_e("CACHE_SEG", "10"))
    # Alertas del dashboard (app/alertas.py) y estado del sensor
    alerta_dias_critico: int = int(_e("ALERTA_DIAS_CRITICO", "1"))
    alerta_dias_pronto: int = int(_e("ALERTA_DIAS_PRONTO", "3"))
    alerta_clear_min: int = int(_e("ALERTA_CLEAR_MIN", "800"))
    alerta_confianza_min: float = float(_e("ALERTA_CONFIANZA_MIN", "0.40"))
    sensor_en_linea_seg: int = int(_e("SENSOR_EN_LINEA_SEG", "60"))
    # Aviso en la pantalla del sensor por MQTT (app/actuador.py). Vacío = desactivado.
    mqtt_host: str = _e("MQTT_HOST")
    mqtt_puerto: int = int(_e("MQTT_PUERTO", "8883"))
    mqtt_tls: bool = _e("MQTT_TLS", "1") not in ("0", "false", "no")
    mqtt_usuario: str = _e("MQTT_USUARIO")
    mqtt_clave: str = _e("MQTT_CLAVE")
    mqtt_alerta_topico: str = _e("MQTT_ALERTA_TOPICO")   # univ/edificio1/piso1/ESP32-<MAC>/<usuario>/in
    mqtt_client_id: str = _e("MQTT_CLIENT_ID", "bananin_api")
    cors_origins: tuple = tuple(o.strip() for o in _e("CORS_ORIGINS", "http://localhost:5173").split(",") if o.strip())

    # LLM: "gemini" (gratis, por defecto) o "anthropic"
    llm_proveedor: str = _e("LLM_PROVEEDOR", "gemini").lower()
    gemini_api_key: str = _e("GEMINI_API_KEY")
    gemini_modelo: str = _e("GEMINI_MODEL", "gemini-3.5-flash-lite")
    # Si el modelo principal está saturado (503), se prueba este. Vacío = sin respaldo.
    gemini_modelo_respaldo: str = _e("GEMINI_MODEL_RESPALDO", "gemini-3.1-flash-lite")
    anthropic_api_key: str = _e("ANTHROPIC_API_KEY")
    anthropic_modelo: str = _e("LLM_MODEL", "claude-haiku-5-5")

    # Vacío = datos/modelo_banano.joblib si existe; "ninguno" = umbrales de tono
    modelo_path: str = _e("MODELO_PATH")
    estado_dir: Path = Path(_e("ESTADO_DIR", str(RAIZ / "estado")))
    tabla_path: Path = Path(_e("TABLA_PATH", str(RAIZ / "datos" / "tabla_contexto.json")))
    compradores_path: Path = Path(_e("COMPRADORES_PATH", str(RAIZ / "datos" / "compradores.json")))
    bananos_path: Path = Path(_e("BANANOS_PATH", str(RAIZ / "datos" / "bananos.json")))

    @property
    def api_key_llm(self) -> str:
        return self.gemini_api_key if self.llm_proveedor == "gemini" else self.anthropic_api_key

    @property
    def llm_modelo(self) -> str:
        return self.gemini_modelo if self.llm_proveedor == "gemini" else self.anthropic_modelo


settings = Settings()
