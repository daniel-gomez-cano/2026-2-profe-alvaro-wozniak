# Receiver Grafana - Sistema de Captura y Visualización de Datos IoT

## Descripción General

Este repositorio contiene un sistema completo para la captura, almacenamiento y visualización de datos IoT que se reciben a través del protocolo MQTT. El sistema está diseñado para procesar datos de dispositivos IoT (ESP32 con sensores TCS34725 de color y MQ-135 de gas) que publican información siguiendo un formato específico por localización geográfica.

### ¿Qué hace este sistema?

1. **Captura de datos**: El servicio `receiver-iot-service` escucha mensajes MQTT de dispositivos IoT.
2. **Filtrado inteligente**: Solo procesa y guarda datos de tópicos que siguen un formato específico por localización.
3. **Almacenamiento temporal**: Los datos se guardan en TimescaleDB, una base de datos optimizada para datos temporales.
4. **Visualización**: Grafana permite visualizar y analizar los datos en tiempo real con dashboards preconfigurados.

---

## Arquitectura del Sistema

```
┌─────────────┐     MQTT (TLS/8883)     ┌──────────────────┐     TCP/5432      ┌─────────────┐
│   ESP32     │ ───────────────────────> │  receiver-iot    │ ─────────────────> │ TimescaleDB │
│  (iot-mqtt- │     univ/edificio1/...   │   service        │                    │             │
│   tls)      │                          │ (Java Spring)    │                    │ (PostgreSQL)│
└─────────────┘                          └──────────────────┘                    └──────┬──────┘
                                                                                      │ TCP/5433
                                                                                      ▼
                                                                              ┌─────────────────┐
                                                                              │     Grafana     │
                                                                              │   (puerto 3000) │
                                                                              │ Dashboards IoT  │
                                                                              └─────────────────┘
```

### Componentes

| Componente | Puerto | Descripción |
|------------|--------|-------------|
| **TimescaleDB** | 5433 | Base de datos PostgreSQL optimizada para series temporales. Almacena las mediciones de los dispositivos. |
| **Receiver IoT Service** | 8085 (mapeado a 8080 interno) | Servicio Java Spring Boot que se suscribe al broker MQTT, filtra mensajes válidos y guarda los datos en TimescaleDB. |
| **Grafana** | 3000 | Interfaz web para visualización y análisis de datos IoT en tiempo real. |

### Red

Todos los servicios se comunican a través de la red interna Docker `red-backend-app` (driver bridge).

---

## Flujo de Datos

1. La **ESP32** (`iot-mqtt-tls`) mide color (TCS34725) y gas (MQ-135) cada 2 segundos.
2. Publica un JSON anidado por sensor al broker MQTT en el tópico `univ/edificio1/<piso>/<id-dispositivo>/<usuario>/out` con TLS en el puerto 8883.
3. El **receiver-iot-service** se suscribe a ese tópico, recibe el mensaje, lo aplanó (uniendo nombres de sensor con campo mediante guion bajo) y guarda cada variable numérica en TimescaleDB con su timestamp.
4. **Grafana** consulta TimescaleDB mediante el datasource provisionado y muestra los datos en paneles de series de tiempo, gauges y un mapa geográfico.

---

## Formato de Tópicos MQTT

El servicio se suscribe al patrón `univ/edificio1/+/+/+/out`.

**Estructura:**
```
univ/edificio1/<piso>/<id-dispositivo>/<usuario>/in
univ/edificio1/<piso>/<id-dispositivo>/<usuario>/out
```

**Campos:**
- `univ`: País / sitio (fijo por el ACL del broker)
- `edificio1`: Edificio / estado
- `<piso>`: Ciudad o piso
- `<id-dispositivo>`: Identificador único del dispositivo (ej. su MAC)
- `<usuario>`: Usuario asociado al dispositivo
- `in` o `out`: Dirección del mensaje (entrada o salida)

**Ejemplos válidos:**
```
univ/edificio1/piso1/ESP32-14C19F3A5994/sensor_01/out
univ/edificio1/piso1/ESP32-14C19F3A5994/sensor_01/in
```

> Solo se archivan los mensajes que viajan por el canal `/out`. Lo que viaja por `/in` son órdenes dirigidas al equipo, y una orden no es una medición.

---

## Formato del Payload

El firmware (`iot-mqtt-tls`) publica un JSON anidado por sensor. El backend (`receiver-iot`) lo aplanó uniendo los nombres con guion bajo, de modo que cada campo numérico queda identificado por `sensor_campo`.

**Ejemplo de payload publicado por el dispositivo:**
```json
{
  "tcs":{"r":0.45,"g":0.32,"b":0.18,"h":210.5,"s":0.6,"v":0.45,"c":31200,"ok":true},
  "mq135":{"mv":420,"rs":12.5,"ratio":0.60,"ok":true},
  "valido":true
}
```

**Variables que se guardan en TimescaleDB** (nombre tras aplanar):
| Variable | Descripción | Rango aproximado |
|----------|-------------|------------------|
| `tcs_r` | Reflectancia roja (TCS34725) | 0..1 |
| `tcs_g` | Reflectancia verde (TCS34725) | 0..1 |
| `tcs_b` | Reflectancia azul (TCS34725) | 0..1 |
| `tcs_h` | Matiz (HSV) | 0..360 |
| `tcs_s` | Saturación (HSV) | 0..1 |
| `tcs_v` | Valor/brillo (HSV) | 0..1 |
| `tcs_c` | Canal clear crudo (luminosidad) | 0..60000 |
| `mq135_mv` | Voltaje del MQ-135 (mV) | — |
| `mq135_rs` | Resistencia del sensor (kOhm) | — |
| `mq135_ratio` | Rs / R0 (menor = más gas) | — |

**Importante:**
- Los campos booleanos (`tcs_ok`, `mq135_ok`, `valido`) se omiten porque no son mediciones.
- Los valores deben ser numéricos. Una variable de texto se omite con un aviso en el registro y el resto del mensaje se archiva igual.
- El contexto —país, edificio, piso, equipo, usuario— viaja en el tópico, no en el payload: repetirlo en cada mensaje es tráfico tirado.

---

## Modelo de Datos en TimescaleDB

La tabla principal es `data` con clave primaria compuesta `(unix_time, variable_id, device_id)`:

| Tabla | Columnas principales |
|-------|---------------------|
| `app_user` | id, username |
| `location` | id, city, state, country, latitude, longitude |
| `device` | id, client-id, user_id, location_id |
| `measurement` | id, name, unit |
| `data` | unix_time, variable_value, base_time, variable_id, device_id |

Todas las variables de un mismo mensaje comparten el mismo `base_time` (instante de medición), lo que permite consultar temperatura y humedad (o cualquier par de variables) en el mismo instante.

---

## Estructura del Proyecto

```
receiver-grafana/
├── compose.yaml              # Configuración de Docker Compose (3 servicios)
├── .env.template             # Plantilla de variables de entorno
├── .env                      # Variables de entorno (no se sube al repo)
├── .gitignore                # Archivos ignorados por Git
├── README.md                 # Este archivo
├── images/                   # Imágenes y recursos visuales
│   ├── arquitectura-sistema.png
│   ├── arquitectura-flujo.png
│   └── .gitkeep
└── grafana/
    ├── dashboards/
    │   └── iot-overview.json     # Dashboard preconfigurado (6 paneles)
    └── provisioning/
        ├── datasources/
        │   └── datasource.yml    # Datasource TimescaleDB provisionado
        └── dashboards/
            └── dashboard.yml     # Proveedor de dashboards
```

---

## Requisitos Previos

- **Docker** y **Docker Compose** (versión 2.0 o superior)
- Acceso a Internet para descargar las imágenes Docker
- Un broker MQTT accesible (por defecto: `ssl://bananin.ddns.net:8883`)

---

## Ejecución Local

### 1. Clonar el repositorio

```bash
git clone <url-del-repositorio>
cd receiver-grafana
```

### 2. Configurar variables de entorno

Copia el archivo de plantilla `.env.template` a `.env` y completa con tus valores reales:

```bash
cp .env.template .env
```

Luego edita el archivo `.env` y completa los siguientes secrets:

#### Secrets de TimescaleDB
- `POSTGRES_PASSWORD`: Contraseña para la base de datos TimescaleDB (debe coincidir con `DB_PASSWORD` y `GRAFANA_DB_PASSWORD`)

#### Secrets del Receiver IoT Service
- `DB_PASSWORD`: Debe ser la misma que `POSTGRES_PASSWORD`
- `MQTT_BROKER`: URL de tu broker MQTT (ej: `ssl://bananin.ddns.net:8883`)
- `MQTT_USERNAME`: Usuario para conectarse al broker MQTT
- `MQTT_PASSWORD`: Contraseña para conectarse al broker MQTT
- `MQTT_CLIENTID`: ID único del cliente MQTT (debe ser el mismo entre reinicios)
- `MQTT_TOPIC`: Tópico MQTT a suscribirse (por defecto: `univ/edificio1/+/+/+/out`)
- `MQTT_QOS`: Calidad de servicio MQTT (por defecto: 0)

#### Secrets de Grafana
- `GF_SECURITY_ADMIN_USER`: Usuario de administrador de Grafana
- `GF_SECURITY_ADMIN_PASSWORD`: Contraseña de administrador de Grafana
- `GF_INSTALL_PLUGINS`: Plugins a instalar (por defecto: `grafana-worldmap-panel`)

#### Secrets de Grafana Datasource
- `GRAFANA_DB_USER`: Usuario de la base de datos para Grafana
- `GRAFANA_DB_PASSWORD`: Contraseña (debe coincidir con `POSTGRES_PASSWORD`)
- `GRAFANA_DB_NAME`: Nombre de la base de datos

**Ejemplo de archivo `.env` configurado:**

```env
# TimescaleDB
POSTGRES_DB=iot_data_db
POSTGRES_USER=iot_db_user
POSTGRES_PASSWORD=a1b2c3d4

# Receiver IoT Service
DB_URL=jdbc:postgresql://timescaledb:5432/iot_data_db
DB_USERNAME=iot_db_user
DB_PASSWORD=a1b2c3d4
JPA_DDL=update
MQTT_BROKER=ssl://bananin.ddns.net:8883
MQTT_CLIENTID=receiver_univ
MQTT_USERNAME=backend_univ
MQTT_PASSWORD=BackendUniv2026
MQTT_TOPIC=univ/edificio1/+/+/+/out
MQTT_QOS=0

# Grafana
GF_SECURITY_ADMIN_USER=admin
GF_SECURITY_ADMIN_PASSWORD=admin123
GF_INSTALL_PLUGINS=grafana-worldmap-panel

# Grafana Datasource
GRAFANA_DB_USER=iot_db_user
GRAFANA_DB_PASSWORD=a1b2c3d4
GRAFANA_DB_NAME=iot_data_db
```

**⚠️ IMPORTANTE:**
- El archivo `.env` contiene información sensible y **NO debe subirse al repositorio**
- Asegúrate de que `.env` esté en tu `.gitignore`
- Usa contraseñas fuertes y únicas para producción

### 3. Iniciar los servicios

```bash
docker compose up -d
```

### 4. Verificar que los servicios están corriendo

```bash
docker compose ps
```

Deberías ver tres servicios con estado "Up":
- `timescale2db` (healthy) — puerto 5433
- `receiver-iot-service` — puerto 8085
- `grafana-iot` — puerto 3000

### 5. Acceder a los servicios

- **Grafana**: `http://localhost:3000` (usuario: `admin`, contraseña: `admin123`)
- **TimescaleDB**: `localhost:5433` (usuario: `iot_db_user`, contraseña: `a1b2c3d4`)
- **Receiver Service**: `http://localhost:8085`

---

## Comandos Útiles

```bash
# Detener servicios
docker compose down

# Detener y eliminar datos (borra todo)
docker compose down -v

# Reiniciar un servicio
docker compose restart receiver-iot-service

# Ver estado
docker compose ps

# Ver logs de todos los servicios
docker compose logs -f

# Ver logs de un servicio específico
docker compose logs -f receiver-iot-service
docker compose logs -f grafana-iot
docker compose logs -f timescale2db

# Actualizar imágenes
docker compose pull && docker compose up -d

# Reconstruir y volver a desplegar el receiver desde código fuente
docker compose up -d --build receiver-iot-service
```

---

## Dashboard de Grafana

El dashboard **"Tablero IoT - TCS y MQ-135"** viene preconfigurado con 6 paneles:

| Panel | Tipo | Descripción |
|-------|------|-------------|
| TCS34725 - Color (r, g, b) | Timeseries | Evolución histórica de la reflectancia de color (rojo, verde, azul) |
| TCS34725 - HSV (h, s, v) | Timeseries | Evolución histórica del color en espacio HSV (matiz, saturación, valor) |
| TCS34725 - Clear (c) | Gauge | Último valor del canal clear (luminosidad cruda) |
| MQ-135 - mv, rs, ratio | Timeseries | Evolución histórica de las lecturas del sensor de gas (voltaje, resistencia, ratio) |
| MQ-135 - Ratio (Rs/R0) | Gauge | Último ratio Rs/R0 (menor = más gas presente) |
| Mapa - Ratio MQ-135 por nodo | Geomap | Mapa con la ubicación de los nodos y el ratio de gas por ubicación |

El dashboard usa el datasource `TimescaleDB` (uid fijo `timescaledb`) provisionado automáticamente. Todas las consultas buscan las variables **por nombre** (no por número), lo que evita depender del orden de inserción en la base de datos.

---

## Verificación del Sistema

### Verificar TimescaleDB
```bash
docker compose exec timescaledb psql -U iot_db_user -d iot_data_db -c "\dt"
```

### Verificar conexión MQTT y recepción de datos
```bash
docker compose logs receiver-iot-service | grep -i "mqtt\|mensaje recibido\|suscrito"
```

### Verificar que hay datos guardados
```bash
docker compose exec timescaledb psql -U iot_db_user -d iot_data_db -c "SELECT m.name as variable, COUNT(*) as registros FROM data d JOIN measurement m ON d.variable_id = m.id GROUP BY m.name ORDER BY m.name;"
```

### Verificar Grafana
1. Accede a `http://localhost:3000`
2. Inicia sesión con `admin` / `admin123`
3. Ve a "Configuration" → "Data Sources"
4. Verifica que "TimescaleDB" esté configurada y con estado "OK"

---

## Solución de Problemas

### Grafana no muestra datos

Grafana **no recibe datos directamente del broker MQTT**. El flujo es:

```
ESP32 → broker MQTT → receiver-iot-service → TimescaleDB → Grafana
```

Si Grafana no muestra datos, verifica en orden:

1. **¿Están los 3 servicios arriba?**
   ```bash
   docker compose ps
   ```

2. **¿El receiver está recibiendo del broker MQTT?**
   ```bash
   docker compose logs receiver-iot-service | tail -30
   ```
   Busca líneas como `Mensaje recibido!!: {...}` o `Suscrito al tópico`.

3. **¿Hay datos en TimescaleDB?**
   ```bash
   docker compose exec timescaledb psql -U iot_db_user -d iot_data_db -c "SELECT * FROM data LIMIT 5;"
   ```

4. **¿El datasource de Grafana está OK?**
   Entra a `http://localhost:3000` → Configuration → Data Sources y confirma que TimescaleDB tenga estado verde.

### El receiver no se conecta al broker MQTT

Revisa los logs y verifica la configuración en tu archivo `.env`:
```bash
docker compose logs receiver-iot-service
```

Asegúrate de que `MQTT_BROKER`, `MQTT_USERNAME`, `MQTT_PASSWORD`, `MQTT_CLIENTID` y `MQTT_TOPIC` coincidan con los valores del broker y del firmware.

### El dispositivo aparece en medio del océano

Los paneles de mapa sitúan cada equipo con las coordenadas de la tabla `location`. Esas coordenadas las pide el receptor a un servicio de geocodificación la primera vez que ve una ciudad. Cuando ese servicio no contesta, la fila se guarda con latitud y longitud en cero (golfo de Guinea). El receptor vuelve a pedir las coordenadas cada vez que encuentra una ubicación sin ellas.

---

## Seguridad

**IMPORTANTE**: Este proyecto usa credenciales por defecto para desarrollo y aprendizaje. **NO uses estas credenciales en producción**.

Para producción:
1. Usa un archivo `.env` con contraseñas fuertes
2. Nunca subas el `.env` a Git
3. Usa túnel SSH en lugar de abrir puertos en el firewall
4. Configura SSL/TLS para todas las conexiones

---

## Proyectos Relacionados

Este proyecto forma parte de un sistema IoT más amplio:

- **`iot-mqtt-tls`**: Firmware para ESP32 que mide color y gas, y publica los datos por MQTT con TLS.
- **`receiver-iot`**: Servicio Java Spring Boot que recibe los mensajes MQTT y los guarda en TimescaleDB.
- **`receiver-grafana`**: Este proyecto. Orquesta TimescaleDB, el receiver y Grafana con Docker Compose, y proporciona el dashboard de visualización.

---

## Notas

- Este sistema está diseñado para aprender sobre IoT, MQTT, bases de datos temporales y observabilidad.
- Puedes modificar el `compose.yaml` para cambiar puertos y configuración.
- Los dashboards de Grafana se pueden personalizar.
- Experimenta con diferentes formatos de tópicos MQTT.