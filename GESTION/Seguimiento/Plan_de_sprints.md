# Plan de sprints y seguimiento del proyecto Bananín

Los sprints se gestionaron en Jira (proyecto KAN, tablero 2). Cada tarea tiene un criterio de aceptación y una etiqueta `evm-Axx` que la liga a una actividad del cronograma, así que el avance de los sprints se mide con el mismo valor ganado del seguimiento EVM (`Seguimiento_EVM_Bananin.md`).

**Resultado:** en 3 sprints se terminaron 43 tareas. El valor ganado pasó de 18 h a 221 h de 249 h, y el último sprint cerró con SPI 0,98 🟢 y CPI 0,93 🟡.

## Línea de tiempo

```mermaid
gantt
  title Sprints del proyecto Bananín (2026)
  dateFormat YYYY-MM-DD
  axisFormat %d-%b
  section Antes de Jira
  Plan v1, hardware y captura (sin sprints)  :done, s0, 2026-10-26, 2026-11-25
  section Sprints en Jira
  Sprint 1 · Datos y etiquetado              :done, s1, 2026-11-26, 2026-12-01
  Sprint 2 · Limpieza, modelos y calidad     :done, s2, 2026-12-02, 2026-12-06
  Sprint 3 · Integración de punta a punta    :done, s3, 2026-12-06, 2026-12-10
  section Hitos
  Replanificación CR-02                      :milestone, 2026-12-05, 0d
  Prueba con el sensor real                  :milestone, 2026-12-08, 0d
  Sustentación (adelantada del 16 al 10-dic) :milestone, 2026-12-10, 0d
```

## Plan frente a lo ejecutado

| Sprint | Fechas | Objetivo del sprint | Tareas terminadas | Entregables aceptados (PR en `main`) | Valor ganado al cierre |
|---|---|---|---:|---|---:|
| Antes de Jira | 26-oct a 25-nov | Alcance, hardware, captura de datos (cronograma v1) | — | A01, A02 y A06 | 18 h (29-nov) |
| Sprint 1 | 26-nov a 1-dic | Datos crudos, análisis exploratorio, guía de etiquetado y acuerdo entre etiquetadores | 5 | Dataset de 54 bananos (PR #12, #13) | 22 h (2-dic) |
| Sprint 2 | 2 a 6-dic | Limpieza y variables, modelos de clasificación, interfaz, plan de calidad, horas del EVM | 14 | Modelos y concordancia (PR #16, #20), interfaz (PR #17), firmware MQTT/TLS (PR #19), nube (PR #22, #24), CR-02 (PR #25) | 141 h (6-dic) |
| Sprint 3 | 6 a 10-dic | Backend, decisión con LLM, chat, clasificador en vivo, validación del cliente y prueba de punta a punta con el sensor real | 24 | Backend (PR #23), LLM y chat (PR #27), clasificador (PR #28), prueba con el sensor real (PR #29), validación RF19 y A05 (PR #30), alertas (PR #31) | 221 h (9-dic) |

Las tareas de cada sprint están en Jira con su sprint asignado; todas quedaron en «Finalizada» al cierre.

## Horas reales por periodo

| Periodo | Horas del equipo | Fuente |
|---|---:|---|
| 23 a 29-nov (sprint 1) | 43,0 | KAN-31 |
| 30-nov a 2-dic | 33,0 | KAN-31 |
| 3 a 5-dic (sprint 2) | 22,0 | KAN-60 |
| 6 a 9-dic (sprint 3) | 26,7 | KAN-60 |

## Seguimiento: qué funcionó y qué se ajustó

| Sprint | Qué salió bien | Qué se ajustó para el siguiente |
|---|---|---|
| Antes de Jira | El nodo y la captura de datos funcionaron | Sin sprints ni registro de horas por día, el atraso del sensor se vio tarde: se adoptaron sprints en Jira desde el 26-nov |
| Sprint 1 | Dataset completo con doble etiquetado | El valor no llegaba a `main` hasta el final: se pidió un PR por tarea |
| Sprint 2 | Seis entregables aceptados en un día (4-dic) | El cronograma v1 ya no era alcanzable: replanificación formal CR-02, aprobada por el patrocinador |
| Sprint 3 | Prueba real de punta a punta (8-dic) y validación escrita del cliente y del bodeguero (9-dic) | Registro diario de horas (KAN-60) y alcance congelado; la prueba de 7 días (A04, KAN-46) no alcanzó a terminarse antes de la sustentación |

**Pendiente honesto:** KAN-46 (prueba de 7 días, A04) quedó cerrada en Jira, pero su evidencia no está en el repo; no se cuenta como valor ganado.
