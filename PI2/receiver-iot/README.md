
# Receiver IoT

Este proyecto es una aplicación desarrollada en **Spring Boot** para recibir, procesar y almacenar datos de dispositivos IoT que se comunican a través del protocolo **MQTT**. Los mensajes de los dispositivos son procesados y almacenados en una base de datos **TimescaleDB**, con el uso de TLS y autenticación mediante usuario y contraseña para garantizar la seguridad de las comunicaciones.

## Características

- **Recepción de datos vía MQTT**: La aplicación escucha mensajes provenientes de dispositivos IoT a través de un broker MQTT.
- **Seguridad**: Uso de **TLS** y autenticación con usuario y contraseña en el broker MQTT.
- **Almacenamiento en TimescaleDB**: Los datos recibidos son almacenados en una base de datos TimescaleDB, optimizada para series temporales.
- **Manejo de diferentes dispositivos**: Soporte para múltiples dispositivos con identificadores únicos (clientId).
- **Organización de datos**: Los datos se almacenan en tablas que aprovechan las funcionalidades de TimescaleDB, como las **hypertables** para optimización de series temporales.

## Arranque rápido

El proyecto ya viene apuntando al broker del codelab (`bananin.ddns.net:8883`,
usuario `backend_univ`) y al tópico `univ/edificio1/+/+/+/out`, así que no hay
que editar ningún archivo para recibir: al arrancar se conecta solo y se
suscribe.

Todo en Docker (TimescaleDB + receptor):

```bash
docker compose --profile app up -d --build
docker compose logs -f receiver-iot-service
```

En el registro deben aparecer la suscripción y los mensajes entrantes:

```plaintext
Suscrito al tópico univ/edificio1/+/+/+/out en ssl://bananin.ddns.net:8883 (primera conexión)
Mensaje recibido!!: {"tcs":...}
```

Si prefieres ejecutar el receptor desde el IDE, levanta solo la base de datos
con `docker compose up -d timescaledb`; la aplicación ya apunta a
`localhost:5433`, que es el puerto donde el compose publica TimescaleDB.

> Solo puede haber un cliente `receiver_univ` conectado a la vez. Si ya hay un
> receptor desplegado, cambia `MQTT_CLIENTID` en el arranque local para no
> expulsarlo del broker.

## Requisitos

- **Java 17** o superior.
- **Docker y Docker Compose** para ejecutar TimescaleDB.
- **Broker MQTT** con soporte de TLS y autenticación de usuario.
- **Certificado raíz de Let's Encrypt** o similar para conexiones seguras.

## Instalación

### 1. Clonar el repositorio

Clona el repositorio en tu máquina local:

```bash
git clone https://github.com/alvaro-salazar/receiver-iot.git
cd receiver-iot
```

### 2. Configurar las propiedades de la aplicación

Los valores por defecto ya apuntan al broker del codelab y a la base de datos
del compose, así que normalmente **no hay que tocar nada**. Solo cambia
**`src/main/resources/application.properties`** (o las variables de entorno
`MQTT_*` / `DB_*`) si usas otro broker o otra base de datos:

```properties
# Configuración del broker MQTT
mqtt.broker.url=ssl://bananin.ddns.net:8883
mqtt.username=backend_univ
mqtt.password=BackendUniv2026
mqtt.client.id=receiver_univ
mqtt.topic=univ/edificio1/+/+/+/out

# Configuración de la base de datos TimescaleDB
spring.datasource.url=jdbc:postgresql://localhost:5433/iot_data_db
spring.datasource.username=iot_db_user
spring.datasource.password=a1b2c3d4
```

### 3. Ejecutar TimescaleDB con Docker

El archivo `compose.yaml` levanta **TimescaleDB** y publica el puerto `5433`
del equipo:

```bash
docker compose up -d timescaledb
```

### 4. Compilar y ejecutar la aplicación

Compila y ejecuta la aplicación usando el wrapper de **Maven**:

```bash
./mvnw clean package -DskipTests
./mvnw spring-boot:run
```

### 5. Visualización de datos

Una vez que la aplicación esté ejecutándose, los datos enviados por los dispositivos IoT serán almacenados en **TimescaleDB**. Puedes acceder a la base de datos utilizando un cliente PostgreSQL para visualizar los datos.

### Ejemplo de consulta SQL en TimescaleDB:

```sql
SELECT d.base_time, m.name, d.variable_value
FROM data d
JOIN measurement m ON m.id = d.variable_id
ORDER BY d.base_time DESC
LIMIT 30;
```

## Esquema de Tópicos MQTT

Los tópicos en los que la aplicación publica y suscribe datos tienen la siguiente estructura:

```plaintext
<pais>/<estado>/<ciudad>/<device-id>/<usuario>/out  // Para publicaciones
<pais>/<estado>/<ciudad>/<device-id>/<usuario>/in   // Para suscripciones
```

### Ejemplo:

```plaintext
colombia/valle/tulua/ESP32-CC50E3B65DD/device1/out
```

### Integración con el ESP32 (MQ-135 + TCS34725)

El firmware de `iot-mqtt-tls` publica en el broker del codelab
(`bananin.ddns.net:8883`, TLS) con el usuario `sensor_01`. El ACL del broker
obliga a que el tópico sea:

```plaintext
univ/edificio1/<piso>/<id-dispositivo>/<usuario>/out
# ejemplo real:
univ/edificio1/piso1/ESP32-CC50E3B65DD/sensor_01/out
```

El receptor se conecta como `backend_univ` y se suscribe a
`univ/edificio1/+/+/+/out`, que el ACL permite porque `backend_univ` puede
suscribirse a `univ/edificio1/#`.

El ESP envía las lecturas agrupadas por sensor:

```json
{
  "tcs":   {"r": 0.12, "g": 0.08, "b": 0.05, "h": 20.0, "s": 0.58, "v": 0.12, "c": 3200, "ok": true},
  "mq135": {"mv": 820, "rs": 12.5, "ratio": 0.60, "ok": true},
  "valido": true
}
```

`MqttController` aplana esos objetos y guarda cada número con el nombre del
sensor como prefijo:

| Campo del JSON | Variable en la base de datos |
|---|---|
| `tcs.r`, `tcs.g`, `tcs.b` | `tcs_r`, `tcs_g`, `tcs_b` |
| `tcs.h`, `tcs.s`, `tcs.v` | `tcs_h`, `tcs_s`, `tcs_v` |
| `tcs.c` | `tcs_c` |
| `mq135.mv`, `mq135.rs`, `mq135.ratio` | `mq135_mv`, `mq135_rs`, `mq135_ratio` |

Los campos booleanos (`ok`, `valido`) describen el estado del dispositivo y no
se guardan como mediciones. Un JSON plano como
`{"temperatura": 24.3, "humedad": 65.1}` se sigue aceptando igual que antes.

## La estampa de tiempo la pone el receptor

Cada medición se guarda con el instante en que el mensaje **llega al receptor**,
no con el instante que informe el dispositivo. La línea responsable está en
`MqttController.processMessage`:

```java
ZonedDateTime instante = ZonedDateTime.now();
```

Es una decisión deliberada y conviene conocer sus dos caras.

### Por qué el reloj del dispositivo no sirve de referencia

Una ESP32 no tiene reloj con batería. Al encenderse su contador arranca en cero
y solo queda en hora cuando un servidor NTP le contesta, lo que exige que la red
ya esté levantada. Un dispositivo recién reiniciado, o uno en una red que
bloquea el puerto 123, publicaría mediciones fechadas en 1970. Confiar en el
reloj del dispositivo equivale a confiar en el reloj peor sincronizado de toda
la flota, y ese reloj no avisa cuando está mal: entrega un número con la misma
seguridad que si fuera correcto.

El receptor, en cambio, corre en un servidor cuyo reloj mantiene el sistema
operativo contra NTP de forma permanente.

### Las variables de un mismo mensaje comparten instante

El instante se calcula una sola vez por mensaje, antes de recorrer el JSON. Las
dos mediciones de `{"temperatura":24.3,"humedad":65.1}` quedan con la misma
estampa. Sin eso caerían en milisegundos distintos y una consulta que cruce
temperatura con humedad tendría que emparejarlas por aproximación en lugar de
por igualdad.

### Lo que esta decisión cuesta

La estampa es hora de llegada, no hora de medición. Entre una y otra median el
tiempo de la red y el que el mensaje haya esperado en el broker. Para datos
ambientales muestreados cada pocos minutos, esa diferencia de segundos queda
por debajo del ruido del propio sensor.

Deja de ser aceptable en un caso concreto: si el dispositivo almacena
mediciones mientras está sin red y las envía todas juntas al reconectar, la
hora de llegada las apilaría en un mismo instante y la serie temporal quedaría
falseada. Un dispositivo con esa capacidad debe incluir su propia estampa en el
payload, y el receptor debe preferirla cuando venga. El firmware de esta serie
no almacena mediciones: publica y olvida.

## Funcionalidades Principales

- **Recepción de datos**: La aplicación escucha los datos enviados por los dispositivos IoT a través de MQTT.
- **Procesamiento de datos**: Los datos se procesan para obtener variables como temperatura, humedad, entre otras, y se almacenan en la base de datos.
- **Reconexión automática**: La aplicación maneja desconexiones de forma automática para reconectarse al broker MQTT en caso de fallos en la conexión.

## Seguridad

- **Conexiones seguras**: El uso de **TLS** asegura que las comunicaciones entre la aplicación y el broker MQTT estén cifradas.
- **Autenticación**: La autenticación mediante usuario y contraseña garantiza que solo dispositivos autorizados puedan conectarse.

## Contribuciones

Las contribuciones son bienvenidas. Si deseas colaborar en el proyecto, abre un **issue** o envía un **pull request** con tus sugerencias.

## Licencia

Este proyecto está bajo la licencia MIT. Consulta el archivo [LICENSE](LICENSE) para más información.
(c) 2025
