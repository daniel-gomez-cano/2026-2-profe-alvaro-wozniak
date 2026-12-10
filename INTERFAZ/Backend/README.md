# Bananín API (FastAPI)

Lee las lecturas del sensor (TimescaleDB, solo lectura), clasifica la etapa, decide el destino con el LLM y la capa de reglas, y responde el chat.

```
lecturas (base o simuladas) → sesión → variables del modelo → etapa E1–E4 (Random Forest) → opciones permitidas (tabla + reglas) → LLM elige y justifica → reglas validan → interfaz
```

## 1. Probar en tu computador (Windows, PowerShell)
```powershell
cd INTERFAZ\Backend
python -m venv .venv
.venv\Scripts\Activate.ps1
pip install -r requirements.txt
copy .env.example .env        # pon tu GEMINI_API_KEY; deja FUENTE_DATOS=simulada si no tienes el túnel
uvicorn app.main:app --reload --port 8000
```
En otra terminal, la interfaz:
```powershell
cd INTERFAZ\Frontend
npm install
npm run dev            # /api se reenvía solo a http://127.0.0.1:8000 (vite.config.js); no definas VITE_API_URL
```
Abre `http://localhost:5173`. `http://localhost:8000/api/salud` muestra la fuente de datos, el LLM configurado y el uso acumulado.

### Fuente de datos (`FUENTE_DATOS`)
- `simulada`: no usa la base. Reproduce como si llegaran del sensor las **lecturas reales** del dataset de captura (`datos/dataset_simulacion.csv`, 54 bananos). Incluye la serie `SIM-LOTE` (de verde a muy maduro) y muestra la etiqueta humana de cada sesión para compararla con la etapa estimada. La interfaz muestra «Datos simulados».
- `base`: lee TimescaleDB. En tu PC necesitas el túnel SSH (`ssh -N -L 5433:127.0.0.1:5433 ...`) y las variables `DB_*` del `.env.example`.

## 2. Decisión (RF15–RF19)
- **Los números los pone el código:** vida útil y rango por etapa, valor en COP/kg (precio base SIPSA × factor de etapa × factor de canal) y compradores. Todo sale de `datos/tabla_contexto.json` y `datos/compradores.json`.
- **Opciones permitidas (reglas, `app/reglas.py`):** (a) el transporte del canal más 1 día de margen no puede superar la vida útil; (b) el canal debe recibir esa etapa; (c) solo valen acciones y canales del catálogo y el canal debe corresponder a la acción.
- **LLM (`app/decision.py`):** recibe la etapa, los días, el COV y la lista cerrada de opciones; elige una y escribe la justificación. Respuesta JSON con esquema fijo (`accion`, `canal`, `justificacion`, `confianza`). Si no cumple el esquema reintenta una vez; si vuelve a fallar, la sesión queda sin destino (RF17) y la interfaz muestra «Sin recomendación por ahora».
- **Reglas después del LLM (RF18):** si la opción elegida no está permitida, se reemplaza por la preferida de la etapa, se marca `corregidaPorReglas` y se guarda la propuesta original.
- **Sin clave del LLM:** se usa la opción preferida de la tabla (`origenDecision: "tabla"`).
- **Proveedor:** Gemini (`LLM_PROVEEDOR=gemini`, `GEMINI_MODEL=gemini-3.5-flash-lite`), temperatura 0. Anthropic queda como alternativa (`LLM_PROVEEDOR=anthropic`). Solo se envían lecturas del banano, nunca datos personales.
- **Registro (RNF18):** cada llamada queda en `estado/estado.db` (tabla `llamadas_llm`) con tokens, latencia y error.

La tabla de contexto es un **supuesto** hasta que el cliente y el bodeguero la validen (RF19). El precio base cita su fuente.

## 3. Chat (RF28–RF29)
`POST /api/chat` arma el contexto con las últimas sesiones del banano, la decisión y su motivo, los canales permitidos y **los descartados con la razón** (para preguntas como «¿por qué no a Bogotá?»), la tabla y los compradores. No guarda estado: cada pregunta va con el contexto completo.

## 4. Botón «Medir banano» (KAN-57)
`POST /api/bananos/{id}/medir`: las lecturas del dispositivo de los próximos `MEDICION_SEG` (60 s) quedan a nombre de ese banano y forman una sesión. En modo simulado toma una lectura real del dataset de inmediato. Las mediciones se guardan en `estado/estado.db`.

## 5. Evidencias del LLM
Con la clave en el `.env`:
```powershell
python -m evidencias.correr_pruebas_llm
```
Hace unas 45 llamadas (unos 4 minutos) y deja en `evidencias/resultados/` los CSV y `resumen.md`: 12 escenarios (RNF07), 20 repeticiones (RNF05), validez del JSON (RNF06), 10 preguntas del chat (RF29) y el registro de llamadas (RNF18). La columna «inventa_datos» del chat se revisa a mano.

Pruebas sin LLM: `python -m pytest -q tests`.

## 6. Endpoints
| Método | Ruta | Respuesta |
|---|---|---|
| GET | `/api/salud` | API, fuente de datos, base, LLM configurado y uso acumulado |
| GET | `/api/bananos` | `["SIM-LOTE", "B049", ...]` (primero el más reciente) |
| GET | `/api/bananos/{id}/sesiones` | sesiones de la más antigua a la más reciente, con decisión |
| POST | `/api/bananos/{id}/medir` | `{bananoId, listoEnSeg, simulada}` |
| POST | `/api/chat` | `{bananoId, mensaje}` → `{respuesta}` |
| GET | `/api/sensor` | Última toma del sensor: `{enLinea, segundos, dispositivo, simulada, lectura}` (en línea si llegó hace ≤ `SENSOR_EN_LINEA_SEG`, 60 s) |
| POST | `/api/dispositivo/aviso` | `{bananoId, titulo}` → muestra «ALERT …» 60 s en la pantalla OLED del sensor (control remoto; 409 si no está configurado) |
| GET | `/api/alertas` | Alertas activas de los bananos medidos con el botón y del sensor: `{alertas: [{nivel, tipo, titulo, mensaje, bananoId}], sensor}` |

**Alertas (`app/alertas.py`).** Cada sesión trae `alertas`. Crítica: vida útil ≤ 1 día («vender o procesar hoy»). Aviso: vida útil ≤ 3 días, lectura atípica (Clear < 800, tono fuera de 10–80° o color casi gris), confianza del modelo < 40 %, sin recomendación del LLM o sensor sin datos. Info: corregida por reglas. No hay alerta por gas: en el dataset el índice del MQ-135 no separa las etapas. Los umbrales se cambian con `ALERTA_DIAS_CRITICO`, `ALERTA_DIAS_PRONTO`, `ALERTA_CLEAR_MIN` y `ALERTA_CONFIANZA_MIN`.

Campos nuevos de cada sesión (la interfaz ignora los que no conoce): `canal`, `canalNombre`, `vidaUtilRango`, `compradores`, `simulada`, `etapaReal`, `clasificador`, `confianzaEtapa`, `probEtapas`, `variablesModelo`.

## 7. Cómo se arman los datos de la base
- **Toma:** filas de `data` con el mismo `device_id` y `unix_time` que traen `tcs_r/g/b/c` y la variable de COV (`mq135_ratio`).
- **Sesión:** tomas separadas por menos de `SESION_GAP_SEG` (600 s) y dentro de la misma ventana de `SESION_MAX_SEG` (300 s), porque la ESP32 envía cada 10 s sin pausa. Mínimo `MIN_TOMAS_SESION` (5).
- **Banano:** los datos no traen su ID. Se asigna con el botón «Medir banano» o por fechas en `datos/bananos.json`. Sin nada de eso, cada dispositivo se muestra como un banano.
- **Tiempo:** el receiver guarda milisegundos (`UNIX_TIME_UNIT=ms`, valor por defecto).
- **Variables del modelo:** las mismas del cuaderno (`crear_features`): promedio y desviación de cromaticidad r y g, NGRDI, H (circular) y S, más `log(mq135_rs)`. En el dataset se calculan entre las 3 zonas del banano; en vivo, entre las tomas de la sesión (el operario gira el banano mientras se mide). Se calculan en SQL (`app/consultas.py`) y en `app/variables.py`.
- **Etapa:** `datos/modelo_banano.joblib`, el Random Forest del cuaderno `PI2/Banano-iot/Modelado/Bananin.ipynb` (color + MQ; exactitud 0,58 y ±1 etapa 0,95 en validación agrupada por banano), exportado ejecutando el cuaderno sin cambios. Devuelve la etapa (1 a 4) y su probabilidad. Si una sesión no trae las variables, se usan umbrales de tono H (provisionales). `MODELO_PATH=ninguno` fuerza los umbrales.
- **Nombres de las etapas:** los de `Archivos Varios/GUIA_ETIQUETADO.md`: E1 verde, E2 verde con amarillo, E3 pintón, E4 maduro.
- **Pendiente (KAN-51):** comprobar con 3 bananos de etapa conocida que las variables en vivo caen en el rango del dataset.

## 8. Despliegue en la EC2
Ver `INTERFAZ/README.md`. En el servidor usa `.env.servidor.example` (con `GEMINI_API_KEY`).

**Aviso en la pantalla del sensor (`app/actuador.py`).** El firmware está suscrito a `<país>/<estado>/<ciudad>/ESP32-<MAC>/<usuario>/in` y muestra 60 s en su pantalla OLED cualquier mensaje que contenga «ALERT». Con `MQTT_HOST`, `MQTT_USUARIO`, `MQTT_CLAVE` y `MQTT_ALERTA_TOPICO` en el `.env`, la API publica ahí (QoS 1, TLS) cada alerta crítica nueva una sola vez, y el dashboard deja enviar cualquier alerta a mano. El usuario MQTT necesita permiso de publicar en ese tópico. Requiere en el firmware el arreglo de `alertTime` (ver `INTERFAZ/DEMO.md`).

**Evidencia de transmisión.** `python -m evidencias.transmision --horas 24` cuenta las tomas recibidas frente a las programadas (una cada 10 s), las que traen los dos sensores y el corte más largo, y escribe `evidencias/resultados/transmision.csv` por hora (RNF01, KAN-46).
