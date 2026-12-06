# Despliegue definitivo en la EC2

Resultado: `https://<SITIO>` abre el dashboard desde cualquier navegador, con usuario y contraseña. La API y el front viven en la EC2 junto al receiver y la base. No hace falta túnel ni nada encendido en tu computador.

```
Navegador --HTTPS 443--> Caddy --/api--> bananin-api --> timescaledb (solo lectura)
                           '--/ (archivos del front)
```
La base y el receiver siguen sin puertos públicos. Solo se abren 80 y 443.

## 1. Security Group
Agrega entrada **80/tcp** y **443/tcp** desde `0.0.0.0/0`. El puerto 22 se queda como está (solo tu IP y la de tu compañero). El 80 hace falta para que Let's Encrypt emita el certificado.

## 2. Rol de lectura para la API
```bash
cd ~/receiver-iot-cloud
docker compose exec timescaledb psql -U iot_db_user -d iot_data_db
```
```sql
CREATE ROLE api_lectura LOGIN PASSWORD '<clave_nueva>';
GRANT CONNECT ON DATABASE iot_data_db TO api_lectura;
GRANT USAGE ON SCHEMA public TO api_lectura;
GRANT SELECT ON ALL TABLES IN SCHEMA public TO api_lectura;
ALTER DEFAULT PRIVILEGES FOR ROLE iot_db_user IN SCHEMA public GRANT SELECT ON TABLES TO api_lectura;
\q
```
Genera la clave con `openssl rand -hex 24`.

## 3. Subir los archivos
Desde tu computador (una sola vez):
```bash
scp -i tu-llave.pem bananin-despliegue.zip ubuntu@<ELASTIC_IP>:~
```
En el servidor:
```bash
sudo apt install -y unzip
unzip -o ~/bananin-despliegue.zip -d ~/receiver-iot-cloud
cd ~/receiver-iot-cloud
```

## 4. Configurar
**a) Dirección del sitio.** Agrega al final del `.env` de esta carpeta (si tu IP es 3.90.12.34, el nombre es `3-90-12-34.sslip.io`, que apunta a tu IP sin registrar dominio):
```env
SITIO=3-90-12-34.sslip.io
COMPOSE_FILE=compose.yaml:compose.web.yaml
```
Con `COMPOSE_FILE`, el comando `docker compose` de siempre ya incluye los dos archivos.

**b) Variables de la API:**
```bash
cp backend/.env.servidor.example backend/.env
nano backend/.env          # DB_PASSWORD (la del paso 2), CORS_ORIGINS con tu SITIO, ANTHROPIC_API_KEY
chmod 600 backend/.env
```
Revisa `UNIX_TIME_UNIT` (`s` o `ms`) mirando un valor de `unix_time` en la base.

**c) Usuario y contraseña de acceso:**
```bash
docker run --rm caddy:2 caddy hash-password --plaintext 'LA_CLAVE_QUE_ELIJAS'
```
Pega el resultado en el `Caddyfile`, reemplazando `PEGA_AQUI_EL_HASH`. El usuario es `bananin`.

## 5. Arrancar
```bash
docker compose up -d --build
docker compose ps                      # timescale2db, receiver-iot-service, bananin-api y caddy arriba
docker compose logs -f caddy           # espera "certificate obtained"
```
Abre `https://3-90-12-34.sslip.io` (con tu SITIO) y entra con el usuario y la clave.

## 6. Verificar
```bash
curl -u bananin:LA_CLAVE https://<SITIO>/api/salud
```
Debe decir `"base_de_datos":"ok"`. Si dice "sin conexión": `docker compose logs bananin-api` (casi siempre es `DB_PASSWORD` o el rol del paso 2).

## Actualizar después
- **Front:** `npm run build` en tu proyecto, y sube la carpeta `dist/` a `~/receiver-iot-cloud/web/dist/`. No hay que reiniciar nada.
- **API:** copia los archivos nuevos a `backend/` y ejecuta `docker compose up -d --build bananin-api`.
- **Nunca uses `docker compose down -v`**: borra los volúmenes y la base.

## Si algo falla
| Síntoma | Qué revisar |
|---|---|
| El navegador no abre el sitio | Security Group con 80 y 443; `SITIO` con la IP correcta y guiones |
| Caddy no obtiene el certificado | `docker compose logs caddy`. Si menciona límites de Let's Encrypt, usa un nombre gratuito de DuckDNS apuntando a tu IP y ponlo en `SITIO` |
| La pantalla dice "El servidor respondió 503" | `docker compose logs bananin-api`: credenciales o rol de la base |
| "Todavía no hay sesiones completas" | Aún no hay 5 tomas con color y MQ-135 en una misma sesión; revisa `datos/bananos.json` y `SESION_GAP_SEG` |
| Pide la clave en cada visita | Es normal si el navegador no la guarda |
