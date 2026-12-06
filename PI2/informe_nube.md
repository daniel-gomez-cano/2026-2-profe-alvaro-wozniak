# Informe de despliegue y guía de acceso a la base de datos

**Proyecto:** captura de datos IoT (ESP32 con sensores TCS34725 y MQ-135) en la nube de AWS
**Fecha del informe:** 5 de diciembre de 2026

> Este documento no contiene contraseñas. Donde aparece `<ELASTIC_IP>`, `<USUARIO_SSH>` o `<CLAVE>`, la persona que administra la instancia debe entregarte el valor real por un canal seguro (gestor de contraseñas, no un chat abierto).

---

## 1. Resumen

Los datos que publica la ESP32 por MQTT ahora se **guardan en la nube**, en una base de datos TimescaleDB que corre en una instancia EC2 de AWS. Un servicio receptor (`receiver-iot-service`) escucha el broker MQTT, convierte cada mensaje y lo guarda. Para leer los datos se usa un **usuario de solo lectura** a través de un **túnel SSH**: la base de datos no está expuesta a Internet.

El flujo es:

```
ESP32 --MQTT/TLS 8883--> broker (bananin.ddns.net) --> receiver-iot-service --> TimescaleDB
                                                       (EC2, Docker Compose)         ^
                                                                                     |
                                                  compañero (túnel SSH, solo lectura)
```

El sistema ya está funcionando: se verificó que llegan las 10 variables de los sensores y que se guardan con su marca de tiempo.

---

## 2. Qué se hizo

1. **Planificación para la capa gratuita de AWS** (~$100 de crédito). Se eligió una instancia EC2 con Docker Compose en vez de RDS, porque RDS no soporta la extensión TimescaleDB y sería más caro.
2. **Simplificación del stack:** se quitó Grafana. En la instancia quedan solo **dos contenedores**: `timescaledb` y `receiver-iot-service`.
3. **Imagen del receiver desde Docker Hub:** `f4rgan2007/bananin-receiver` (etiqueta `latest`). No se usó ECR.
4. **Preparación del servidor:** Docker y Docker Compose, firewall (UFW) con solo el puerto 22, y la carpeta `~/receiver-iot-cloud` con el `compose.yaml` y el `.env`.
5. **Seguridad de red:** los puertos de la base (5433) y del receiver (8085) se enlazan a `127.0.0.1`, es decir, solo son accesibles desde dentro de la instancia. Desde fuera solo se puede entrar por SSH.
6. **Ampliación del disco:** el volumen original de 8 GB se llenó al descargar la imagen. Se amplió el volumen EBS a 16 GB y se extendió la partición.
7. **Verificación de datos:** se confirmó que se guardan las 10 variables (`tcs_r, tcs_g, tcs_b, tcs_h, tcs_s, tcs_v, tcs_c, mq135_mv, mq135_rs, mq135_ratio`) y que el tiempo está en **milisegundos**.

### Componentes finales

| Componente | Detalle |
|---|---|
| Instancia | EC2 con Ubuntu, disco de 16 GB, Elastic IP |
| `timescaledb` | Imagen `timescale/timescaledb:latest-pg14`, contenedor `timescale2db`, volumen `timescale-data` |
| `receiver-iot-service` | Imagen `f4rgan2007/bananin-receiver`, se conecta a `ssl://bananin.ddns.net:8883` |
| Tópico MQTT | `univ/edificio1/+/+/+/out` |
| Archivos en la instancia | `~/receiver-iot-cloud/compose.yaml` y `~/receiver-iot-cloud/.env` |
| Reinicio | `restart: unless-stopped`: los contenedores vuelven solos tras un reinicio |

### Problemas encontrados y cómo se pueden solucionar

| Problema | Causa | Solución |
|---|---|---|
| Fechas en el año 58898 | `unix_time` está en milisegundos | Se divide entre 1000 al convertir |

---

## 3. Estado actual y pendientes

Marca lo que ya esté hecho y lo que falte. Lo más importante para la seguridad de los datos es el respaldo.

- [x] Receiver y base de datos corriendo en la EC2
- [x] Llegan las 10 variables y siguen entrando datos nuevos
- [x] Base de datos y receiver no expuestos a Internet
- [x] **Usuario de solo lectura `equipo_lectura` creado** (sección 8)
- [ ] **Acceso SSH del compañero configurado** (sección 8)
- [ ] Prueba de reinicio de la instancia (`sudo reboot`) y verificar que todo vuelve solo
- [ ] Presupuesto con alerta en AWS Billing

---

## 4. Guía para el compañero: cómo conectarse a la base de datos

### 4.1 Qué necesitas recibir de quien administra la instancia

| Dato | Ejemplo |
|---|---|
| IP de la instancia (`<ELASTIC_IP>`) | Una dirección IPv4 |
| Usuario SSH (`<USUARIO_SSH>`) | `companero` |
| Usuario de la base de datos | `equipo_lectura` |
| Contraseña de la base (`<CLAVE>`) | La entrega el administrador por un canal seguro |
| Nombre de la base | `iot_data_db` |

Y debes **entregar tú** al administrador:
1. Tu **llave pública SSH** (nunca la privada).
2. Tu **IP pública** (búscala en cualquier página tipo "cuál es mi IP"), para que la autorice en el firewall de AWS.

### 4.2 Crear tu llave SSH

En tu computador (Windows 10/11 con PowerShell, macOS o Linux):

```bash
ssh-keygen -t ed25519 -C "tu-nombre"
```

Acepta la ruta por defecto. Luego muestra la llave pública y envíala al administrador:

```bash
# macOS / Linux
cat ~/.ssh/id_ed25519.pub

# Windows (PowerShell)
type $env:USERPROFILE\.ssh\id_ed25519.pub
```

La llave **privada** (`id_ed25519`, sin `.pub`) no la compartas con nadie.

### 4.3 Abrir el túnel SSH

La base de datos solo acepta conexiones desde dentro de la instancia, así que primero abres un túnel desde tu computador. Deja esta terminal abierta mientras trabajes:

```bash
ssh -N -L 5433:127.0.0.1:5433 <USUARIO_SSH>@<ELASTIC_IP>
```

Si no muestra nada y el cursor se queda esperando, es normal: el túnel está activo.

> **Si tienes un TimescaleDB o PostgreSQL local en el puerto 5433**, cámbialo para evitar el choque: `ssh -N -L 5434:127.0.0.1:5433 <USUARIO_SSH>@<ELASTIC_IP>`, y usa el puerto `5434` en todos los pasos siguientes.

### 4.4 Conectarte a la base

Con el túnel abierto, usa estos datos:

- **Host:** `localhost`
- **Puerto:** `5433` (o `5434` si lo cambiaste)
- **Base de datos:** `iot_data_db`
- **Usuario:** `equipo_lectura`
- **Contraseña:** `<CLAVE>`



### 4.5 Qué datos hay y cómo están organizados

| Tabla | Contenido |
|---|---|
| `data` | Una fila por cada variable de cada medición. Columnas: `unix_time`, `variable_value`, `base_time`, `variable_id`, `device_id` |
| `measurement` | Catálogo de variables: `id`, `name`, `unit` |
| `device` | Dispositivos que publican |
| `location` | Ubicación asociada a cada dispositivo |
| `app_user` | Usuarios asociados a los dispositivos |

Para ver las columnas exactas de cualquier tabla, dentro de `psql` ejecuta `\d nombre_tabla` (por ejemplo `\d device`).

**Variables disponibles** (cada mensaje, cada 10 segundos, guarda estas 10):

| Variable | Descripción | Rango aproximado |
|---|---|---|
| `tcs_r`, `tcs_g`, `tcs_b` | Reflectancia roja, verde y azul | 0..1 |
| `tcs_h` | Matiz (HSV) | 0..360 |
| `tcs_s`, `tcs_v` | Saturación y valor/brillo (HSV) | 0..1 |
| `tcs_c` | Canal clear crudo (luminosidad) | 0..60000 |
| `mq135_mv` | Voltaje del sensor de gas (mV) | — |
| `mq135_rs` | Resistencia del sensor (kΩ) | — |
| `mq135_ratio` | Rs/R0 (menor = más gas) | — |

**Puntos que debes tener en cuenta:**

1. **`unix_time` está en milisegundos.** Para convertirlo a fecha usa `to_timestamp(unix_time/1000.0)`. Sin la división, las fechas salen en el año 58898.
2. **Todas las variables de un mismo mensaje comparten el mismo instante**, así que puedes cruzarlas entre sí.
3. **Los campos booleanos del dispositivo** (`ok`, `valido`) **no se guardan**, porque no son mediciones. Si ves en los logs `"valido":false` o `"mq135":{"ok":false}`, significa que la ESP32 marcó esa lectura como no confiable (por ejemplo, el MQ-135 necesita tiempo de calentamiento), pero los valores numéricos se guardan igual. Si necesitas filtrar lecturas no válidas, hay que cambiar el receiver para que guarde esa bandera.
4. **La ubicación puede venir con latitud y longitud en cero.** El receiver intenta geocodificar el tópico (`univ/edificio1/piso1`) como si fuera una ciudad real y no la encuentra. No afecta a los datos de los sensores, solo a la tabla `location`.

### 4.6 Consultas de ejemplo

**Últimas mediciones:**
```sql
SELECT to_timestamp(d.unix_time/1000.0) AS ts, m.name AS variable, d.variable_value AS valor
FROM data d JOIN measurement m ON m.id = d.variable_id
ORDER BY d.unix_time DESC LIMIT 20;
```

**Cuántos registros hay por variable:**
```sql
SELECT m.name AS variable, COUNT(*) AS registros
FROM data d JOIN measurement m ON d.variable_id = m.id
GROUP BY m.name ORDER BY m.name;
```

**Rango de fechas disponible:**
```sql
SELECT to_timestamp(MIN(unix_time)/1000.0) AS desde,
       to_timestamp(MAX(unix_time)/1000.0) AS hasta
FROM data;
```

**Una sola variable en las últimas 24 horas:**
```sql
SELECT to_timestamp(d.unix_time/1000.0) AS ts, d.variable_value AS ratio
FROM data d JOIN measurement m ON m.id = d.variable_id
WHERE m.name = 'mq135_ratio'
  AND d.unix_time >= extract(epoch from now() - interval '1 day') * 1000
ORDER BY d.unix_time;
```

**Una fila por medición, con una columna por variable** (formato ancho, útil para análisis). En Python con pandas:
```python
ancho = df.pivot_table(index=["ts", "device_id"], columns="variable", values="valor").reset_index()
ancho.to_csv("datos_ancho.csv", index=False)
```

### 4.7 Exportar a CSV desde la terminal

```bash
psql "host=localhost port=5433 dbname=iot_data_db user=equipo_lectura" -c \
"\copy (SELECT to_timestamp(d.unix_time/1000.0) AS ts, d.device_id, m.name AS variable, d.variable_value AS valor
        FROM data d JOIN measurement m ON m.id = d.variable_id
        ORDER BY d.unix_time) TO 'datos.csv' CSV HEADER"
```

### 4.8 Reglas de uso

- Tu usuario es de **solo lectura**: puedes consultar y exportar, pero no modificar ni borrar. Si intentas un `DELETE` o `UPDATE`, saldrá `permission denied`, y es lo esperado.
- La instancia es pequeña (2 GB de RAM). **Evita consultas enormes sin filtro**: usa `WHERE` por fecha y `LIMIT` cuando explores, y descarga rangos acotados.
- **No compartas la contraseña** ni la dejes escrita en código que subas a Git.
- Cierra el túnel (`Ctrl+C` en su terminal) cuando termines.
- No intentes abrir el puerto 5433 al público ni conectar directo a la IP. El acceso es solo por túnel.

### 4.9 Problemas frecuentes

| Síntoma | Causa probable | Qué hacer |
|---|---|---|
| `Permission denied (publickey)` al abrir el túnel | Tu llave pública no está en el servidor, o usas otro usuario o llave | Confirma con el administrador y usa `ssh -i ruta/de/tu/llave ...` si no es la llave por defecto |
| `Connection timed out` | Tu IP pública cambió y el firewall de AWS no la reconoce | Envía tu IP nueva al administrador |
| `connection refused` en `localhost:5433` | El túnel no está abierto, o el puerto local está ocupado | Abre el túnel; si hay un PostgreSQL local, usa el puerto 5434 |
| `password authentication failed` | Contraseña incorrecta | Pídela de nuevo al administrador |
| `permission denied for table ...` | Tabla nueva sin permiso de lectura | Avisa al administrador |
| Fechas en el año 58898 | Falta dividir `unix_time` entre 1000 | Usa `to_timestamp(unix_time/1000.0)` |

---

## 5. Guía para el administrador: dar y quitar acceso

Se ejecuta en la instancia, dentro de `~/receiver-iot-cloud`.

**5.1 Crear el usuario de solo lectura en la base** (una sola vez):
```bash
docker compose exec timescaledb psql -U iot_db_user -d iot_data_db
```
```sql
CREATE ROLE equipo_lectura LOGIN PASSWORD '<CLAVE>';
GRANT CONNECT ON DATABASE iot_data_db TO equipo_lectura;
GRANT USAGE ON SCHEMA public TO equipo_lectura;
GRANT SELECT ON ALL TABLES IN SCHEMA public TO equipo_lectura;
ALTER DEFAULT PRIVILEGES FOR ROLE iot_db_user IN SCHEMA public
  GRANT SELECT ON TABLES TO equipo_lectura;
\q
```
Genera la contraseña con `openssl rand -hex 24`.

**5.2 Crear el usuario Linux del compañero** (sin permisos de administrador y sin grupo `docker`):
```bash
sudo adduser --disabled-password --gecos "" companero
sudo mkdir -p /home/companero/.ssh
echo "<LLAVE_PUBLICA_DEL_COMPAÑERO>" | sudo tee /home/companero/.ssh/authorized_keys
sudo chown -R companero:companero /home/companero/.ssh
sudo chmod 700 /home/companero/.ssh
sudo chmod 600 /home/companero/.ssh/authorized_keys
```

**5.3 Abrir el puerto 22 para su IP:** EC2 → Security Groups → tu grupo → *Edit inbound rules* → añade SSH (puerto 22) con su IP pública en formato `x.x.x.x/32`.

**5.4 Probar el acceso:** pídele que abra el túnel y ejecute `SELECT COUNT(*) FROM data;`. Luego verifica que `DELETE FROM data;` da `permission denied`.

**5.5 Quitar el acceso** cuando ya no lo necesite:
```bash
sudo deluser --remove-home companero
```
y borra su regla del Security Group. Si quieres invalidar la contraseña de la base: `ALTER ROLE equipo_lectura PASSWORD '<NUEVA>';`.

Si más de una persona necesita acceso, crea un usuario de base y un usuario Linux **por persona**, para poder revocar a uno sin afectar al resto.

---

## 6. Operación y mantenimiento (administrador)

```bash
cd ~/receiver-iot-cloud
docker compose ps                              # estado de los servicios
docker compose logs -f receiver-iot-service    # logs del receiver
df -h /                                        # espacio en disco
```

**Reglas importantes:**
- **Nunca ejecutes `docker compose down -v` en la instancia:** el `-v` borra los volúmenes y con ellos todos los datos.
- **Mantén un solo receiver conectado al broker con el mismo `MQTT_CLIENTID`.** Si alguien levanta un receiver local con `receiver_univ`, el de la nube y el local se expulsan en bucle. Usa un ID distinto en cada uno.
- Los cambios en el `.env` se aplican con `docker compose up -d`, no con `restart`.
- `POSTGRES_PASSWORD` solo se aplica la primera vez que se crea la base. Para cambiar la contraseña después, usa `ALTER ROLE iot_db_user PASSWORD '...'` y actualiza también `DB_PASSWORD` en el `.env`.
- Revisa el espacio en disco cada semana el primer mes. Con un dato cada 10 segundos se estima un crecimiento de 0.2–0.5 GB al mes, pero conviene confirmarlo con `df -h /`.

**Respaldo manual rápido:**
```bash
docker compose exec -T timescaledb pg_dump -U iot_db_user iot_data_db | gzip > backup_$(date +%F).sql.gz
```
Para automatizarlo con S3 y cron, sigue la Fase 8 del documento `plan-despliegue-aws.md`.

---
