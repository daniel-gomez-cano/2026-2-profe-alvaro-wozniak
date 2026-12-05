## Proyecto Integrador II

## Carpetas del proyecto

- **`Banano-iot/`**: firmware para tomar mediciones de bananos con una ESP32 y sensores de color y gas. Guarda las lecturas en la placa y permite exportarlas a CSV para formar un dataset.
- **`iot-mqtt-tls/`**: firmware para ESP32 que mide con sensores y envía las lecturas por MQTT con conexión segura (TLS). También incluye configuración Wi-Fi y actualizaciones del firmware.
- **`receiver-iot/`**: servicio que recibe los mensajes MQTT de los dispositivos, los procesa y almacena las mediciones en TimescaleDB.
- **`receiver-grafana/`**: reúne con Docker el servicio receptor, la base de datos TimescaleDB y Grafana, para consultar y visualizar las mediciones en dashboards.

En conjunto, `iot-mqtt-tls/` envía las mediciones al broker MQTT; `receiver-iot/` las recibe y guarda; y `receiver-grafana/` facilita su visualización. `Banano-iot/` es un proyecto aparte para recopilar datos de bananos y exportarlos como dataset.

_Archivo de ESTADO para la materia que dice arriba, si quieren usarlo para ayudarme a llevar registro del estado de los proyectos se los agradecería, básicamente ponen su tarea, una descripción pequeña, qué porcentaje de terminado llevan, hasta qué día es y el/los responsable/s que están trabajando en esa tarea._

- P1: Codelab 1 - Leer el codelab sobre  - 100% - 09/2026 _todos_
- P2: Codelab 2 - Leer codelab sobre - 100% - 09/2026 _todos_
- P3: Google Colab 1 - Falta entregar link al correo del profe - 09/2026 90%
- P4: Google Colab 2 - Ni idea ya investigo - 0% - 7/10/2026 _todos_
- P3: Estudiar para test - Entrega el link de un notebook de Colab, calificado contra la rúbrica. - 0% - 7/10/2026 _todos_
- Próximamente...

