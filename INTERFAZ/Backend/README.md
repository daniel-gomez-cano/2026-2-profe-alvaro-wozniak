# Bananín API (FastAPI)

Lee los datos que guarda el receiver en TimescaleDB (solo lectura) y los entrega al front.

## 1. Rol de solo lectura para la API
En el servidor (Fase 5.2 de tu plan), un rol distinto al de tu compañero:
```sql
CREATE ROLE api_lectura LOGIN PASSWORD '<clave_3>';
GRANT CONNECT ON DATABASE iot_data_db TO api_lectura;
GRANT USAGE ON SCHEMA public TO api_lectura;
GRANT SELECT ON ALL TABLES IN SCHEMA public TO api_lectura;
ALTER DEFAULT PRIVILEGES FOR ROLE iot_db_user IN SCHEMA public GRANT SELECT ON TABLES TO api_lectura;
```

## 2. Probar en tu computador (túnel SSH)
```bash
ssh -N -L 5433:127.0.0.1:5433 companero@<ELASTIC_IP>      # deja esta terminal abierta
cd bananin-api
python -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
cp .env.example .env                                       # completa DB_PASSWORD (y la clave del LLM si la tienes)
uvicorn app.main:app --reload --port 8000
```
Revisa `http://localhost:8000/api/salud` y la documentación en `/docs`.
En el front: `VITE_API_URL=http://localhost:8000` en su `.env` y reinicia `npm run dev`.

## 3. Desplegarla en la EC2 (tercer servicio del compose)
Copia la carpeta `bananin-api/` a `~/receiver-iot-cloud/backend/` y agrega al `compose.yaml`:
```yaml
  bananin-api:
    build: ./backend
    container_name: bananin-api
    env_file: ./backend/.env          # con DB_HOST=timescaledb y DB_PORT=5432
    ports:
      - '127.0.0.1:8000:8000'
    volumes:
      - api-estado:/app/estado
    depends_on:
      timescaledb:
        condition: service_healthy
    networks:
      - red-backend-app
    restart: unless-stopped
    logging: *default-logging
```
y `api-estado:` en la sección `volumes`. Luego `docker compose up -d --build bananin-api`.
Mientras solo esté abierto el puerto 22, el front la alcanza con otro túnel: `ssh -N -L 8000:127.0.0.1:8000 ubuntu@<ELASTIC_IP>`.
Para publicarla hace falta un proxy con HTTPS (Caddy o Nginx) y autenticación; no está incluido.

## 4. Endpoints
| Método | Ruta | Respuesta |
|---|---|---|
| GET | `/api/salud` | estado de la API, de la base y uso acumulado del LLM |
| GET | `/api/bananos` | `["B01", ...]` |
| GET | `/api/bananos/{id}/sesiones` | sesiones de la más antigua a la más reciente |
| POST | `/api/chat` | `{bananoId, mensaje}` → `{respuesta}` |

## 5. Cómo se arman los datos (revisa que coincida con tu firmware)
- **Toma:** filas de `data` con el mismo `device_id` y `unix_time`. Cuenta solo si trae `tcs_r/g/b/c` y la variable de COV.
- **Sesión:** tomas del mismo dispositivo separadas por menos de `SESION_GAP_SEG` (600 s). Solo se muestran las que tienen al menos `MIN_TOMAS_SESION` (5).
- **Banano:** los datos no traen su ID. Sin configuración, cada dispositivo es un banano. Para asignarlos por fechas, edita `datos/bananos.json`.
- **Color:** promedio de la sesión → tono H (RF11). No usa `tcs_h` del firmware.
- **Índice de COV:** promedio de `mq135_ratio` (cambia con `COV_VARIABLE`). Confirma qué calcula el firmware ahí; el acta define el índice como valor crudo ÷ línea base.
- **Tiempo:** `UNIX_TIME_UNIT=s` o `ms` según lo que guarde el receiver (tu plan deja la duda abierta; revisa un valor de `unix_time`).
- **Etapa:** provisional, por umbrales de tono H (`app/etapas.py`). Sustitúyela con tu modelo entrenado (`MODELO_PATH`).
- **Decisión:** solo la sesión más reciente de cada banano pasa por el LLM; el resto usa la tabla de contexto. Se calcula una vez y se guarda en `estado/estado.db`, junto con el registro de llamadas (RNF18).
  Si el LLM falla dos veces con el esquema, la sesión sale sin destino (RF17) y no se reintenta durante 2 minutos. Sin `ANTHROPIC_API_KEY`, se usa la acción de la tabla.
- **Tabla de contexto:** `datos/tabla_contexto.json`. Todos los valores son supuestos (RF19) hasta que el cliente los valide.

## 6. Pruebas
```bash
python -m pytest tests
```
Cubren sesiones, reglas RF18, esquema del LLM (con un LLM simulado) y cambio de unidades de tiempo.
