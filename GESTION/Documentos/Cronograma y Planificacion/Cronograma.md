# Plan de cronograma del proyecto Bananin

**Versión 2.0 (línea base v2), 5-dic-2026.** Reemplaza la versión 1.0 del 9-nov (PR #5) mediante el cambio de alcance **CR-02**, explicado al final.
La versión 1.0 queda en el historial de Git y el seguimiento EVM la conserva para los cortes del 1-nov al 4-dic.

## Fases

| Fase | Periodo | Qué se hizo o se hará | Estado al cierre (10-dic) |
|---|---|---|---|
| 1. Alcance y hardware | 26-oct a 18-nov | Decisión sobre el MQ-135; compra, montaje, calibración y firmware de captura | Terminada |
| 2. Captura y etiquetado | 19-nov a 4-dic | Captura de 54 bananos (sesiones del 19 al 29-nov), doble etiquetado y concordancia | Terminada (guía validada por el bodeguero el 9-dic) |
| 3. Clasificación | 19-nov a 4-dic | Limpieza, variables, validación por banano y comparación de 7 modelos | Terminada |
| 4. Nube | 28-oct a 5-dic | Firmware MQTT/TLS con OTA, broker `bananin.ddns.net`, receptor y TimescaleDB en AWS | Terminada (evidencia en `main` el 6-dic); la prueba de 7 días (A04) no se completó |
| 5. Interfaz | 3 a 4-dic | Interfaz React: Inicio, Historial y Chat, con datos de demostración | Terminada |
| 6. Último sprint de integración | **6 a 9-dic** | Backend `bananin-api`, LLM de decisión, chat, despliegue y prueba de punta a punta | Terminada (9-dic) |
| 7. Pruebas, documentación y demo | 10 a 16-dic | Pruebas de aceptación, README, ensayo y demo (H5) | Terminada el 10-dic: el docente adelantó la sustentación |

## Cronograma por actividad (línea base v2)

| ID | Actividad | Inicio | Fin | Horas | Responsable | Criterio de aceptación | Estado al 5-dic |
|---|---|---|---|---:|---|---|---|
| A01 | Revisar el alcance y decidir sobre el MQ-135 | 26-oct | 27-oct | 4 | Daniel | Decisión registrada en el repo | Aceptada (9-nov) |
| A02 | Verificar compras, conexiones, calibración y firmware | 26-oct | 29-oct | 14 | Santiago Avalo | Nodo midiendo ambos sensores | Aceptada (18-nov) |
| A03 | Envío de lecturas por MQTT/TLS al broker | 28-oct | 4-dic | 14 | Edward / Santiago Avalo | Lecturas publicadas con TLS (criterio adaptado) | Aceptada (4-dic) |
| A04 | Prueba de transmisión continua de 7 días en la nube | 6-dic | 12-dic | 8 | Santiago Avalo | ≥ 95 % de tomas recibidas en TimescaleDB (RNF01) | No completada: la ESP32 no transmitió 7 días seguidos (EV = 0) |
| A05 | Confirmación del bodeguero de la guía de etiquetado E1–E4 | 6-dic | 9-dic | 6 | Edward | Confirmación escrita y guía v1.0 en `main` (RNF16) | Aceptada (9-dic, validada por el bodeguero) |
| A06 | Adquirir los bananos e iniciar el seguimiento | 26-oct | 30-oct | 4 | Edward | Bananos con ID único | Aceptada (2-dic) |
| A07 | Captura de 54 bananos y consolidación del dataset (**CR-01**) | 19-nov | 4-dic | 26 | Edward / John | Dataset de 54 bananos en `main`, con doble etiqueta | Aceptada con CR-02 (6-dic) |
| A08 | Acuerdo entre etiquetadores y kappa ponderado | 16-nov | 4-dic | 4 | Edward | Informe de concordancia | Aceptada (4-dic) |
| A09 | Limpieza, variables y particiones por banano | 19-nov | 4-dic | 14 | John / Santiago Avalo | Sin fuga entre entrenamiento y validación | Aceptada (4-dic) |
| A10 | Entrenar y comparar modelos de clasificación | 23-nov | 4-dic | 26 | John | Matrices de confusión y métricas por banano | Aceptada (4-dic) |
| A11 | Tabla de contexto, compradores, reglas y decisión con LLM | 6-dic | 8-dic | 20 | Daniel | RF15–RF19; misma acción en ≥ 18/20; ≥ 10/12 escenarios | Aceptada (9-dic) |
| A12 | Clasificador exportado, paridad en vivo y opciones de venta en Inicio | 6-dic | 9-dic | 10 | John / Santiago Useche | `predecir()` en el repo; 3 bananos reales a ±1 etapa | Aceptada (9-dic) |
| A13 | Interfaz: Inicio con el último dato | 3-dic | 4-dic | 12 | Santiago Useche | RF20, RF21 | Aceptada (4-dic) |
| A14 | Interfaz: Historial, filtros y descarga CSV | 3-dic | 4-dic | 13 | Santiago Useche | RF24–RF27 (CSV) | Aceptada (4-dic) |
| A15 | Chat con datos almacenados (LLM) | 8-dic | 9-dic | 20 | Daniel | RF28–RF29, 10 preguntas de prueba | Aceptada (7-dic) |
| A16 | Pruebas de integración y aceptación | 10-dic | 12-dic | 8 | Santiago Useche / todos | Criterios de la EDT verificados | Ejecutada el 10-dic (sustentación adelantada) |
| A17 | README, configuración, evidencias y guion de la demo | 10-dic | 15-dic | 9 | Santiago Useche / Daniel | Instalación reproducible (RNF17) | Ejecutada el 10-dic (README, guion y evidencias en `main`) |
| A18 | Demostración de punta a punta y entrega (H5) | 16-dic | 16-dic | 3 | Todos | Demo en vivo completa | Ejecutada el 10-dic (demo en vivo ante el docente) |
| A19 | Despliegue en AWS del receptor y TimescaleDB (**nueva**) | 4-dic | 5-dic | 10 | Santiago Avalo | 10 variables llegando cada 10 s; puertos de la base cerrados; plan y compose sin secretos en `main` | Aceptada (6-dic) |
| A20 | Backend `bananin-api` y botón «Medir banano» (**nueva**) | 6-dic | 8-dic | 16 | Santiago Useche / Daniel | La interfaz muestra datos reales sin modo de demostración | Aceptada (9-dic) |
| A21 | Despliegue de `bananin-api` y prueba de punta a punta (**nueva**) | 8-dic | 9-dic | 8 | Daniel / Santiago Avalo | Un banano real medido de sensor a dashboard y chat | Aceptada (9-dic, prueba con el sensor real del 8-dic) |
| | **Total (BAC v2)** | | | **249** | | | |

Tareas de Jira con la etiqueta `evm-Axx`: cada tarea dice a qué actividad aporta.

## Hitos

| Hito | Fecha | Evidencia | Estado |
|---|---|---|---|
| H1. Acta y arranque | 9-oct | Acta firmada | Cumplido |
| H2. Nodo sensor | 21-oct (real: 18-nov) | Montaje, calibración y transmisión | Cumplido con retraso |
| H3. Dataset | 18-nov (real: 4-dic) | 54 bananos con doble etiquetado | Cumplido con retraso (CR-01) |
| H4. Modelos y decisión | 2-dic → **9-dic** | Clasificador validado; LLM, tabla de contexto y reglas | Cumplido el 9-dic (CR-02) |
| H5. Integración y entrega | 16-dic | Demo de punta a punta, pruebas y documentación | Cumplido el 10-dic (adelantado del 16-dic) |

## Distribución del esfuerzo por entregable

| Entregable | v1 (h) | v2 (h) | Actividades v2 |
|---|---:|---:|---|
| E1 Hardware, firmware y conectividad | 40 | 50 | A01, A02, A03, A04, A19 |
| E2 Dataset, etiquetado y concordancia | 40 | 40 | A05, A06, A07, A08 |
| E3 Preprocesamiento y clasificación | 40 | 40 | A09, A10 |
| E4 Backend, LLM, tabla de contexto y reglas | 30 | 46 | A11, A12, A20 |
| E5 Interfaz: Inicio e Historial | 25 | 25 | A13, A14 |
| E6 Chat | 20 | 20 | A15 |
| E7 Integración, pruebas, documentación y demo | 20 | 28 | A16, A17, A18, A21 |
| **Total** | **215** | **249** | |

Son horas estimadas de planificación, no horas trabajadas. Las horas reales se registran en Jira (KAN-31 y KAN-60).

## Control de cambios

| Cambio | Fecha | Qué cambia | Por qué | Aprueba | Estado |
|---|---|---|---|---|---|
| v1.0 | 9-nov | Primera línea base, A01–A18, 215 h (PR #5) | — | Equipo | Reemplazada |
| CR-01 | propuesto el 2-dic | A07 pasa de "seguimiento diario de 25 bananos" a "captura de 54 bananos (sesiones del 19 al 29-nov) con doble etiquetado" | Así se recolectaron los datos; el seguimiento diario de 25 bananos no se hizo | Se incorpora en CR-02 | Absorbido |
| **CR-02** | **5-dic** | Incluye CR-01. Agrega A19 (despliegue en la nube, +10 h), A20 (backend, +16 h) y A21 (despliegue de la API y prueba de punta a punta, +8 h): trabajo que el producto necesita y que no estaba en la v1. Reprograma A04, A05, A11, A12 y A15 al 6–12-dic y redefine A03, A04, A05 y A12 según lo que de verdad se hace. Las 9 actividades aceptadas se registran con su fecha real de fin. BAC: 215 → 249 h. Ninguna actividad de la v1 se elimina. | El cronograma v1 no reflejaba el trabajo real del equipo (nube, backend) y sus fechas ya no eran alcanzables. Se replanifica el trabajo restante; los cortes anteriores no se recalculan. | Edward Pinto (patrocinador según la RACI) y Daniel Gómez (gerente), al aprobar el PR que trae esta versión; se informa al docente | **Propuesto: se aplica al mezclar el PR** |
