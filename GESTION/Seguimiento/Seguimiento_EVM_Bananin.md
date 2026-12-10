# Bananin — Seguimiento semanal con EVM (valor ganado)

> **Corte de este reporte: 9-dic-2026 (cierre del sprint 3), con la línea base v2 (CR-02).** Los cortes del 1-nov al 4-dic se conservan tal como se calcularon con la línea base v1, y el del 5-dic tal como se publicó. Seguimiento semana a semana desde el inicio de la ejecución (26-oct-2026). Proyecto IoT de clasificación de maduración de banano (ESP32-S3 + TCS34725 + MQ-135) · Gestión de Proyectos de Software · Univalle · Equipo: Daniel Gómez Cano (gerente), Santiago Avalo Monsalve, Edward Pinto Granados, Santiago Useche Tascón, John Sebastián Londoño y Jorman Botero.

| Dato | Valor |
|---|---|
| Unidad de medida | **Horas-persona (h)** para PV, EV, AC y BAC |
| **BAC** | **215 h** con la línea base v1 (cortes S1 a S6, hasta el 4-dic) · **249 h** con la línea base v2 (desde el 5-dic, CR-02, §9) |
| Regla de avance | **0/100**: una actividad aporta EV solo cuando está terminada **y aceptada** |
| Cortes reportados | S1 (1-nov) · S2 (8-nov) · S3 (15-nov) · S4 (22-nov) · S5 (29-nov) · S6 parcial (2-dic) · S6 al 4-dic · S6c al 5-dic con la v2 · **S6 cierre (6-dic) y S7 parcial (9-dic) con la v2 y AC real (§10)** |
| Cálculo reproducible | `evm/calcular_evm.py` (v1), `evm/evm_v2.py` (v2) y `evm/evm_corte_9dic.py` (cortes del 6 y 9-dic), con los datos de `GESTION/Seguimiento/evm/datos/` |

## Actualización 9-dic: corte S7, cierre del sprint 3 (línea base v2)

Este es el primer corte con **todas las horas registradas**: las del 3 al 9-dic se anotaron por persona y por día en Jira (KAN-60), así que el AC ya no es una cota. El detalle completo está en §10.

| Indicador (línea base v2, BAC 249 h) | S6 cierre (6-dic) | S7 parcial (9-dic) | Semáforo al 9-dic |
|---|---:|---:|:--:|
| PV | 158,1 h | 225,6 h | — |
| EV (regla 0/100) | 141,0 h | **221,0 h** | — |
| AC (real) | 217,0 h | **237,7 h** | — |
| SPI = EV / PV | 0,89 🟡 | **0,98** | 🟢 |
| CPI = EV / AC | 0,65 🔴 | **0,93** | 🟡 |
| EAC = BAC / CPI | 383 h | **268 h** (+7,6 % sobre el BAC) | — |
| TCPI = (BAC − EV) / (BAC − AC) | 3,38 🔴 | 2,48 | 🔴 |

**Lectura:** en el sprint 3 (6–9 dic) se aceptaron 8 actividades (+116 h de EV): el dataset (A07) y la nube (A19) con el CR-02; el chat (A15); y la decisión con LLM y reglas (A11), el clasificador con paridad en vivo (A12), el backend (A20) y la prueba de punta a punta con el sensor real (A21). A esto se suma la guía de etiquetado validada por el bodeguero (A05). **El cronograma queda prácticamente al día (SPI 0,98 🟢) y el costo pasa de rojo a ámbar (CPI 0,93 🟡).** Lo que no se recupera es el sobrecosto de noviembre: con 237,7 h gastadas ya no se puede cerrar dentro de las 249 h (TCPI 2,48 🔴). El pronóstico honesto es un **EAC de ≈ 268 h**: unas 19 h por encima del BAC v2 y 53 h por encima del BAC v1. Quedan 28 h de valor por ganar (A04, A16, A17 y A18) hasta el 16-dic.

## Actualización 5-dic: replanificación con la línea base v2 (CR-02)

El 5-dic el equipo actualizó el cronograma (`GESTION/Documentos/Cronograma y Planificacion/Cronograma.md`, versión 2.0) con un cambio de alcance formal, **CR-02**. Este cambio:
- incorpora el CR-01, que reconoce el dataset de 54 bananos;
- agrega 34 h de trabajo que el producto necesita y que no estaba en la línea base v1: despliegue en la nube (A19), backend (A20) y despliegue de la API (A21);
- reprograma el trabajo restante al último sprint (6–9 dic) y a la semana de cierre (10–16 dic).

El BAC pasa de 215 h a **249 h**. **Los cortes anteriores no se recalculan:** del 1-nov al 4-dic se reportan con la v1 y desde el 5-dic con la v2 (§9).

| Indicador (línea base v2) | Al 5-dic, al aprobarse CR-02 | Semáforo | Proyección al 9-dic si el sprint se completa | Semáforo |
|---|---:|:--:|---:|:--:|
| PV | 141,0 h | — | 225,6 h | — |
| EV | 131,0 h (141,0 h cuando A19 llegue a `main`) | — | 221,0 h | — |
| AC | ≥ 189,0 h† | — | sin registrar aún | — |
| SPI = EV / PV | **0,93** (1,00 con A19) | 🟡 (🟢) | **0,98** | 🟢 |
| CPI = EV / AC | **≤ 0,69**† | 🔴 | ≥ 0,95 solo si las horas del 3 al 9-dic suman ≤ 43,6 h | según horas |

† Faltan por registrar las horas del 3 al 5-dic (KAN-60).

**Lectura:** con la línea base v2 el cronograma queda casi al día (SPI 0,93 en ámbar). El costo sigue en rojo porque las horas ya gastadas no se recuperan: el CPI acumulado no llega a verde esta semana salvo que las horas del 3 al 9-dic sumen como máximo 43,6 h, algo poco probable con 6 integrantes. Por eso, además del acumulado, se reporta el **CPI de la semana**: si el sprint se completa, las 80 h de valor de la semana dan un CPI semanal ≥ 0,95 mientras el equipo gaste ≤ 84 h entre el 6 y el 9-dic.

## Resumen del estado al 4-dic (línea base v1)

| Indicador | Valor al 4-dic | Semáforo |
|---|---:|:--:|
| PV (plan) | 160,3 h (74,6 % del BAC) | — |
| EV (valor ganado) | 105,0 h (48,8 % del BAC) | — |
| AC (costo real) | ≥ 189,0 h† | — |
| SPI = EV / PV | **0,65** | 🔴 |
| CPI = EV / AC | **≤ 0,56**† | 🔴 |
| EAC = BAC / CPI | ≥ 387 h† (cota baja: EAC₂ = ≥ 299 h†) | — |
| TCPI = (BAC − EV) / (BAC − AC) | ≥ 4,23† | 🔴 |

† El AC de este corte incluye solo las horas reportadas en KAN-31 hasta el 2-dic: las horas trabajadas el 3 y 4-dic (entre ellas las de los PR #16 a #20) todavía no se han registrado. El AC real es mayor, así que el CPI real es menor que el mostrado y el EAC, el ETC, el VAC y el TCPI son provisionales. El SPI no depende de las horas.

**Lectura:** el proyecto **mejoró de forma visible al cierre del 4-dic, pero sigue atrasado y con un costo superior al valor aceptado**. El EV pasó de 22 h (2-dic) a 105 h (4-dic) cuando se aceptaron el modelo de clasificación, la interfaz web, el envío por MQTT y el informe de concordancia (PR #16, #17, #19 y #20: A03, A08, A09, A10, A13 y A14, +83 h); el SPI subió de 0,15 a 0,65 y el CPI de 0,12 a ≤ 0,56†, todavía en rojo. El equipo aplicó al menos 189 h (88 % del BAC y 118 % de las horas que el plan preveía a esta fecha) y hay 105 h de entregables aceptados, lo que equivale a lo que el plan preveía tener hacia el 23-nov (≈ 11 días de atraso). Siguen sin valor ganado la prueba continua de 7 días (A04), la guía de etiquetado validada (A05), el seguimiento diario del dataset (A07), el LLM y las reglas (A11–A12), el chat con datos almacenados (A15) y las pruebas y la demo (A16–A18). Este documento muestra los cálculos, las causas comprobables en el repositorio, lo que sí avanzó y el plan de recuperación.

### Lo que se aceptó el 4-dic y lo que todavía no cuenta como valor ganado

**Aceptado el 4-dic (+83 h):** A09 y A10 con el PR #16 (cuaderno del modelo clasificador: limpieza, variables derivadas, validación por banano y comparación de 7 modelos en 3 conjuntos de variables; Random Forest final con exactitud 0,583 y acierto ±1 etapa de 0,945); A13 y A14 con el PR #17 (interfaz web en React: inicio con la última lectura, historial con filtros y descarga CSV, y pantalla del asistente); A03 con el PR #19 (firmware que publica las lecturas por MQTT con TLS, incorporado como submódulo `PI2/iot-mqtt-tls`) y A08 con el PR #20 (script de concordancia y etiquetas de dos etiquetadores: 54 de 54 sesiones, acuerdo exacto 74,1 %, diferencia ≤ 1 etapa 100 %, kappa ponderado cuadrático 0,895).

La regla 0/100 solo reconoce actividades terminadas y aceptadas. Estos avances son reales y están en el repositorio, pero no completan el criterio de ninguna actividad pendiente:

- **Dataset por encima de la meta:** 54 bananos (B002–B056) frente a los 25 planeados (216 %), 301 lecturas únicas y las cuatro etapas cubiertas de forma balanceada (11, 13, 14 y 16 bananos por etapa).
- **Guía de etiquetado y fotos (PR #20):** el PR agregó `Archivos Varios/GUIA_ETIQUETADO.md` y las fotos de ejemplo E1–E4, pero la propia guía se declara «borrador v0.1» pendiente de la confirmación del bodeguero; por eso A05 sigue en 0 % hasta esa validación.
- **Interfaz del asistente (PR #17):** la pantalla del chat y el contrato del API (`/api/chat`) ya están, pero el backend, la base de datos y el LLM que responden con datos almacenados no están en `main`; por eso A15 sigue en 0 %.
- **Seguridad:** `secrets.h` se retiró del repositorio y se dejó un archivo de ejemplo (PR #15).
- **Gestión documentada:** acta, EDT con RACI, requisitos, cronograma, presupuesto, plan de calidad y registro de 19 riesgos ya están en `main` (fuera del BAC de desarrollo).
- **Esfuerzo sostenido:** entre 23 y 43 h por semana del equipo; al menos 189 h acumuladas.

**SPI por entregable al corte** (PV y EV por entregable; el AC se reporta solo en total):

| Entregable | PV (h) | EV (h) | SPI | Semáforo |
|---|---:|---:|---:|:--:|
| E1 Hardware, firmware y conectividad | 40,0 | 32,0 | 0,80 | 🔴 |
| E2 Dataset, etiquetado y concordancia | 40,0 | 8,0 | 0,20 | 🔴 |
| E3 Preprocesamiento y clasificación ML | 40,0 | 40,0 | 1,00 | 🟢 |
| E4 Backend, LLM, tabla de contexto y reglas | 30,0 | 0,0 | 0,00 | 🔴 |
| E5 Dashboard e historial | 10,3 | 25,0 | 2,42 | 🟢 |
| E6 Chatbot | 0,0 | 0,0 | n/a (aún no inicia) | — |
| E7 Integración, pruebas, documentación y demo | 0,0 | 0,0 | n/a (aún no inicia) | — |

---

## 1. Línea base y BAC

### 1.1 Entregables principales (WBS) y porcentaje del BAC

Los siete entregables salen de la «distribución del esfuerzo» del `Cronograma.md`; cada uno cuelga de un paquete de la EDT oficial (`EDT_Bananin_criterios_RACI.md`).

| ID | Entregable | Paquete EDT | % del BAC | BAC parcial (h) |
|---|---|---|---:|---:|
| E1 | Hardware, firmware y conectividad (nodo ESP32-S3 + TCS34725 + MQ-135) | 2.1.1 | 18,6 % | 40 |
| E2 | Dataset, etiquetado y concordancia | 2.1.2 | 18,6 % | 40 |
| E3 | Preprocesamiento y clasificación ML | 2.1.2 | 18,6 % | 40 |
| E4 | Backend, LLM, tabla de contexto y reglas | 2.2.1 | 14,0 % | 30 |
| E5 | Dashboard e historial | 2.1.3 / 2.2.2 / 1 | 11,6 % | 25 |
| E6 | Chatbot | 3 | 9,3 % | 20 |
| E7 | Integración, pruebas, documentación y demo | 0 y 4 | 9,3 % | 20 |
| | **TOTAL** | | **100 %** | **215** |

### 1.2 Cronograma: semana de inicio y fin

Semana 1 = 26-oct → 1-nov; semana 8 = 14-dic → 16-dic (fecha de entrega fijada por el curso). Para medir con la regla 0/100 cada entregable se descompone en actividades (A01–A18) con criterio de aceptación; la actividad A07 del cronograma (26 h) se partió en tres tramos (13 + 9 + 4 h) **sin cambiar el total**, para que un trabajo largo no dé un SPI artificialmente bajo.

| Act. | Actividad | Entregable | Inicio | Fin | Sem. inicio | Sem. fin | Horas | % BAC | Criterio de aceptación (0/100) |
|---|---|---|---|---|:-:|:-:|---:|---:|---|
| A01 | Revisar el alcance y decidir sobre el MQ-135 | E1 | 26-oct | 27-oct | S1 | S1 | 4 | 1,9 % | Decisión sobre el MQ-135 acordada con el patrocinador y el equipo, por escrito. |
| A02 | Verificar compras, conexiones, calibración y firmware | E1 | 26-oct | 29-oct | S1 | S1 | 14 | 6,5 % | TCS34725 y MQ-135 leen > 0 con LED encendido; calibración con blanco/gris; firmware cargado. |
| A03 | Validar envío al backend, sesiones y desconexiones | E1 | 28-oct | 1-nov | S1 | S1 | 14 | 6,5 % | Toma enviada por HTTPS llega completa (2xx); 10 min sin WiFi: llegan todas, en orden, sin duplicados. |
| A04 | Prueba de transmisión continua de 7 días | E1 | 26-oct | 1-nov | S1 | S1 | 8 | 3,7 % | ≥ 7 días continuos con ≥ 95 % de tomas recibidas con ambas lecturas (RNF01). |
| A05 | Protocolo y guía visual de etiquetado E1–E4 | E2 | 26-oct | 29-oct | S1 | S1 | 6 | 2,8 % | Guía escrita y revisada antes de etiquetar, con criterios y fotos; escala validada por el bodeguero. |
| A06 | Adquirir los 25 bananos e iniciar el seguimiento | E2 | 26-oct | 30-oct | S1 | S1 | 4 | 1,9 % | ≥ 25 bananos con ID único y primeros registros (RF06). |
| A07.1 | Sesiones y revisión de datos, tramo 1 (30-oct → 8-nov) | E2 | 30-oct | 8-nov | S1 | S2 | 13 | 6,0 % | Sesiones registradas (≥ 1/día/banano) y datos revisados en el tramo. |
| A07.2 | Sesiones y revisión de datos, tramo 2 (9 → 15-nov) | E2 | 9-nov | 15-nov | S3 | S3 | 9 | 4,2 % | Igual, para el tramo; sin huecos de más de 1 día por banano. |
| A07.3 | Completar el seguimiento y cerrar el dataset (16 → 18-nov) | E2 | 16-nov | 18-nov | S4 | S4 | 4 | 1,9 % | 25 bananos con seguimiento completo y 100 % de sesiones con etiqueta de los dos etiquetadores. |
| A08 | Acuerdo entre etiquetadores y kappa ponderado | E2 | 16-nov | 18-nov | S4 | S4 | 4 | 1,9 % | Informe con % ±1 y kappa ponderado cuadrático con script del repo (RF09). |
| A09 | Limpiar datos, variables y particiones por banano | E3 | 19-nov | 22-nov | S4 | S4 | 14 | 6,5 % | Variables de RF11 y particiones por banano sin fuga (RF13). |
| A10 | Entrenar y comparar dos modelos | E3 | 23-nov | 27-nov | S5 | S5 | 26 | 12,1 % | 2 modelos × 2 configuraciones con matriz de confusión, exactitud y ±1 etapa (RF14). |
| A11 | Tabla de contexto, LLM y reglas | E4 | 19-nov | 30-nov | S4 | S6 | 20 | 9,3 % | Tabla de contexto validada por el cliente; JSON de esquema fijo; reglas con casos de prueba. |
| A12 | Integrar clasificador y decisión comercial (H4) | E4 | 28-nov | 2-dic | S5 | S6 | 10 | 4,7 % | Misma acción ≥ 18/20, 100 % JSON válido, ≥ 10/12 escenarios correctos. |
| A13 | Dashboard y vista del último dato | E5 | 3-dic | 6-dic | S6 | S6 | 12 | 5,6 % | Muestra RGB, COV, etapa, vida útil, destino y justificación; se actualiza sin recargar. |
| A14 | Historial, filtros y descarga PDF/CSV | E5 | 3-dic | 8-dic | S6 | S7 | 13 | 6,0 % | Lista, filtros por fecha y etapa, descarga PDF/CSV idéntica a lo filtrado. |
| A15 | Chatbot y consultas sobre datos almacenados | E6 | 5-dic | 9-dic | S6 | S7 | 20 | 9,3 % | Responde con datos almacenados y dice cuando el dato no existe. |
| A16 | Pruebas de integración y aceptación | E7 | 10-dic | 12-dic | S7 | S7 | 8 | 3,7 % | Criterios de aceptación de la EDT verificados con evidencia. |
| A17 | README, configuración, evidencias y demostración | E7 | 10-dic | 15-dic | S7 | S8 | 9 | 4,2 % | Una persona externa reproduce instalación y una lectura solo con el README. |
| A18 | Demostración de punta a punta y entrega (H5) | E7 | 16-dic | 16-dic | S8 | S8 | 3 | 1,4 % | Demo en vivo completa; el cliente confirma que la recomendación le sirve. |
| | **Total** | | | | | | **215** | **100 %** | |

Hitos del cronograma: H1 9-oct · H2 21-oct · H3 18-nov · H4 2-dic · H5 16-dic (demo y entrega).

### 1.3 BAC definido y justificado

**Mi BAC = 215 · unidades: horas-persona.**

- **Por qué horas:** el plan del repositorio está en horas (40 + 40 + 40 + 30 + 25 + 20 + 20 = 215) y el trabajo real se puede registrar en horas sin fricción; así PV, EV y AC quedan en la **misma unidad** (regla de validez 4).
- **Por qué no pesos:** el presupuesto en dinero ($163.232 COP, `Presupuesto.md`) cubre solo hardware y bananos; el esfuerzo del equipo no cuesta dinero en este proyecto.
- **Por qué no puntos de historia:** el proyecto no tiene backlog estimado en puntos.
- **Fuera del BAC:** el trabajo anterior al 26-oct (Acta, requisitos, EDT, compras) y la redacción de entregables de la materia (Calidad, Riesgos, este seguimiento) no entran en AC.

### 1.4 PV acumulado por semana (completo desde el inicio)

PV repartido linealmente por día calendario entre el inicio y el fin de cada actividad (método del codelab).

| Semana | Fecha de corte | PV semanal (h) | **PV acumulado (h)** | PV acumulado (% BAC) |
|---|---|---:|---:|---:|
| S0 | 25-oct | 0,0 | **0,0** | 0,0 % |
| S1 | 1-nov | 53,9 | **53,9** | 25,1 % |
| S2 | 8-nov | 9,1 | **63,0** | 29,3 % |
| S3 | 15-nov | 9,0 | **72,0** | 33,5 % |
| S4 | 22-nov | 28,7 | **100,7** | 46,8 % |
| S5 | 29-nov | 41,7 | **142,3** | 66,2 % |
| S6 | 6-dic | 36,3 | **178,7** | 83,1 % |
| S7 | 13-dic | 30,3 | **209,0** | 97,2 % |
| S8 | 16-dic | 6,0 | **215,0** | 100,0 % |

### 1.5 Reglas de validez (se verificaron antes de calcular)

- ✅ **BAC definido y fijo** (215 h). No se ha aprobado ningún cambio de alcance; el registro de cambios está en la sección 6.
- ✅ **PV = % del plan que debería estar listo a la fecha** (tabla 1.4, calculado con código a partir de las fechas de la tabla 1.2).
- ✅ **EV solo sube con actividades terminadas y aceptadas** (regla 0/100, sección 2): ninguna actividad aporta «70 %».
- ✅ **AC = horas realmente reportadas por cada integrante** (secciones 3 y 8.1), no las planeadas. Son aproximaciones del propio equipo, no un registro continuo (ver limitaciones, sección 8.3).
- ✅ **PV, EV y AC en la misma unidad:** horas-persona.

---

## 2. Regla 0/100 y registro de aceptaciones

**Definición de «aceptada»** (coherente con la definición de terminado del equipo, `Calidad.md`): la actividad cumple su criterio **y** la evidencia está en la rama `main` mediante un Pull Request revisado por una persona distinta de quien lo escribió. La fecha de aceptación es la del merge. Mientras no se cumpla, la actividad vale **0 %**.

| Act. | Horas | Estado al 4-dic | Fecha de aceptación | Evidencia / por qué no |
|---|---:|:-:|---|---|
| A01 | 4 | ✅ Aceptada | 9-nov | PR #5 (9-nov): cronograma y presupuesto incluyen el MQ-135 (2 unidades), que el acta ya incorporaba como segundo sensor |
| A02 | 14 | ✅ Aceptada | 18-nov | PR #9 (firmware, 18-nov) y PR #11 («Sensor listo para crear el dataset», 18-nov); calibración documentada en `PI2/Banano-iot/GUIA_DATASET.md` |
| A03 | 14 | ✅ Aceptada | 4-dic | PR #19 (mezclado el 4-dic, aprobado por dos revisores distintos del autor): incorpora como submódulo `PI2/iot-mqtt-tls` (repositorio `Edward-Pinto/iot-mqtt-tls`) el firmware que publica en tiempo real las lecturas del TCS34725 y del MQ-135 por MQTT con TLS hacia el broker de la clase y la base de datos en AWS EC2 (según la descripción del PR); el firmware reconecta solo al broker y trae pruebas unitarias. Criterio adaptado a MQTT con TLS; no hay evidencia escrita de la prueba de 10 min sin WiFi |
| A04 | 8 | ⬜ No aceptada (EV = 0) | — | No hay evidencia de la prueba continua de 7 días: el firmware MQTT es de los días 3 y 4-dic y no hay registro de un periodo continuo con ≥ 95 % de tomas recibidas. |
| A05 | 6 | ⬜ No aceptada (EV = 0) | — | El PR #20 (4-dic) agregó `Archivos Varios/GUIA_ETIQUETADO.md` y las fotos E1–E4, pero la guía se declara «borrador v0.1» pendiente de la confirmación del bodeguero y el criterio exige la escala validada. Entra en cuanto se documente esa validación. |
| A06 | 4 | ✅ Aceptada | 2-dic | PR #12 y #13 (2-dic): 54 bananos con ID único (B002–B056) y 301 lecturas únicas en 13 archivos CSV de `PI2/Banano-iot/datasets/` |
| A07.1 | 13 | ⬜ No aceptada (EV = 0) | — | No hay sesiones en el tramo 30-oct → 8-nov: el primer archivo del dataset es del 19-nov. |
| A07.2 | 9 | ⬜ No aceptada (EV = 0) | — | No hay sesiones en el tramo 9 → 15-nov. |
| A07.3 | 4 | ⬜ No aceptada (EV = 0) | — | Los 54 bananos del dataset se midieron **una sola vez** (cada uno tiene un único día de medición y una única etapa): no es el seguimiento diario de 25 bananos que exige el criterio, aunque el PR #20 ya aporta el doble etiquetado de las 54 sesiones. |
| A08 | 4 | ✅ Aceptada | 4-dic | PR #20 (mezclado el 4-dic, aprobado por dos revisores distintos del autor): `Archivos Varios/concordancia.py` y las etiquetas de dos etiquetadores (`Etiquedo/etiquetador_A.csv` y `etiquetador_B.csv`, 54 sesiones cada uno). Informe generado con ese script (`evm/datos/concordancia_informe.md`): 54 de 54 sesiones etiquetadas por ambos, acuerdo exacto 74,1 %, diferencia ≤ 1 etapa 100 %, kappa ponderado cuadrático 0,895 |
| A09 | 14 | ✅ Aceptada | 4-dic | PR #16 (mezclado el 4-dic, 2 aprobaciones de revisores distintos del autor): cuaderno `PI2/Banano-iot/Modelado/Bananin.ipynb` con limpieza y análisis exploratorio, variables derivadas (cromaticidad r y g, NGRDI, H, S y log MQ) y validación `StratifiedGroupKFold` agrupada por `id_banano` (ningún banano está a la vez en entrenamiento y prueba; el escalado va dentro del Pipeline) |
| A10 | 26 | ✅ Aceptada | 4-dic | PR #16 (4-dic): 7 clasificadores (regresión logística, KNN, SVM, árbol, Random Forest, Gradient Boosting y referencia Dummy) sobre 3 conjuntos de variables (color original, color derivado y color + MQ-135), 4 folds × 5 semillas; reporta exactitud, F1, MAE y acierto ±1 etapa, con matriz de confusión; Random Forest final: exactitud 0,583 y ±1 etapa 0,945 en validación cruzada |
| A11 | 20 | ⬜ No aceptada (EV = 0) | — | No hay en `main` una tabla de contexto agronómica validada por el cliente ni código del LLM. |
| A12 | 10 | ⬜ No aceptada (EV = 0) | — | Depende de la tabla de contexto y del LLM (A11): no hay en `main` ni la tabla validada ni el LLM, aunque el clasificador (A10) ya está aceptado. |
| A13 | 12 | ✅ Aceptada | 4-dic | PR #17 (mezclado el 4-dic, aprobado por dos revisores distintos del autor): pantalla Inicio de `INTERFAZ/Frontend` con R·G·B·Clear, índice COV, etapa, vida útil, destino recomendado y justificación; actualización automática cada 10 s contra el API definido en el README del frontend (el backend y la base de datos no se incluyen en ese PR) |
| A14 | 13 | ✅ Aceptada | 4-dic | PR #17 (4-dic): pantalla Historial con lista de sesiones, filtros por fecha y etapa y descarga CSV de lo filtrado (no incluye PDF) |
| A15 | 20 | ⬜ No aceptada (EV = 0) | — | Programada desde el 5-dic. El PR #17 (4-dic) ya trae la pantalla del asistente y el contrato del API (`/api/chat`), pero en `main` no están el backend, la base de datos ni el LLM que responden con datos almacenados y avisan cuando el dato no existe. |
| A16 | 8 | ⬜ No aceptada (EV = 0) | — | Programada para después del corte (aún no corresponde). |
| A17 | 9 | ⬜ No aceptada (EV = 0) | — | Programada para después del corte (aún no corresponde). |
| A18 | 3 | ⬜ No aceptada (EV = 0) | — | Programada para después del corte (aún no corresponde). |

**EV acumulado al 4-dic:** A01 (4 h) + A02 (14 h) + A06 (4 h) + A09 (14 h) + A10 (26 h) + A13 (12 h) + A14 (13 h) + A03 (14 h) + A08 (4 h) = **105 h**.

> **Nota sobre el dataset.** En `main` hay 54 bananos (B002–B056) y 301 lecturas únicas en 13 archivos CSV (distribución por etapa: E1 = 11, E2 = 13, E3 = 14, E4 = 16 bananos). Es trabajo real y útil, pero se recolectó con un diseño distinto al de la línea base (una medición por banano en lugar del seguimiento diario de 25). Por eso la regla 0/100 reconoce A06 y A08 (informe de concordancia sobre el doble etiquetado) y deja A07.1–A07.3 en cero por su propio criterio (seguimiento diario de 25 bananos); el cambio de diseño se trata en la sección 6 como cambio de alcance que debe aprobar el patrocinador, no se «cuela» en el EV. El modelo (A09–A10) sí se acepta porque su criterio —variables, particiones por banano sin fuga, modelos comparados con matriz de confusión, exactitud y ±1 etapa— se cumple sobre el dataset disponible.

---

## 3. Curva S (PV, EV y AC acumulados)

### 3.1 Tabla de la curva S

> Esta sección es la curva S con la línea base v1 (hasta el 4-dic). La curva actualizada al 9-dic, con la línea base v2 y el AC real día a día, está en **§10.4**.

| Semana | Corte | PV sem. (h) | **PV acum. (h)** | EV sem. (h) | **EV acum. (h)** | AC sem. (h) | **AC acum. (h)** |
|---|---|---:|---:|---:|---:|---:|---:|
| 0 | 25-oct | 0,0 | 0,0 | 0,0 | 0,0 | 0,0 | 0,0 |
| 1 | 1-nov | 53,9 | **53,9** | 0,0 | **0,0** | 23,0 | **23,0** |
| 2 | 8-nov | 9,1 | **63,0** | 0,0 | **0,0** | 26,0 | **49,0** |
| 3 | 15-nov | 9,0 | **72,0** | 4,0 | **4,0** | 32,0 | **81,0** |
| 4 | 22-nov | 28,7 | **100,7** | 14,0 | **18,0** | 32,0 | **113,0** |
| 5 | 29-nov | 41,7 | **142,3** | 0,0 | **18,0** | 43,0 | **156,0** |
| 6 (parcial) | 2-dic | 7,7 | **150,0** | 4,0 | **22,0** | 33,0 | **189,0** |
| 6 (al 4-dic) | 4-dic | 10,3 | **160,3** | 83,0 | **105,0** | sin registrar | **≥ 189,0†** |
| 6 (completa) | 6-dic | 36,3 | **178,7** | — | — | — | — |
| 7 | 13-dic | 30,3 | **209,0** | — | — | — | — |
| 8 | 16-dic | 6,0 | **215,0** | — | — | — | — |

En la semana 6 hay dos cortes: el del 2-dic (PV semanal = acumulado al 2-dic menos el del 29-nov) y el del 4-dic (incremento respecto del 2-dic). La semana 6 completa, la 7 y la 8 solo tienen PV porque todavía no ocurren.

† El AC de este corte incluye solo las horas reportadas en KAN-31 hasta el 2-dic: las horas trabajadas el 3 y 4-dic (entre ellas las de los PR #16 a #20) todavía no se han registrado. El AC real es mayor, así que el CPI real es menor que el mostrado y el EAC, el ETC, el VAC y el TCPI son provisionales. El SPI no depende de las horas.

### 3.2 Gráfico

![Curva S de Bananin: PV, EV y AC acumulados](evm/curva_S_Bananin.png)

### 3.3 Interpretación de la posición de las tres líneas

- **AC (verde) sube casi en línea recta y cruza al PV (azul) en la semana 3.** El equipo reportó entre 23 y 43 h por semana; al 4-dic lleva al menos 189 h frente a 160 h planeadas (118 %). Se está gastando **más esfuerzo del que el plan suponía**, no menos.
- **EV (naranja) por debajo de PV y de AC, pero con un salto el 4-dic.** Con 105 h frente a 160 h planeadas, SV = −55,3 h: el proyecto sigue **atrasado**, aunque la brecha se redujo de −128,0 h (2-dic) a −55,3 h. La línea es un escalón porque cada actividad aporta todo su valor el día que se acepta: sube el 9-nov (A01), el 18-nov (A02), el 2-dic (A06), el 4-dic (A03, A08, A09, A10, A13, A14) y está plana entre esas fechas.
- **La distancia vertical entre AC y EV (≥ 84 h, CV = −84,0 h†)** es el esfuerzo que todavía no se convirtió en actividades aceptadas: se gastan ≈ **1,8 h por cada hora de valor aceptado** (eran 8,6 h el 2-dic).
- **Brecha que se cierra, pero no del todo:** EV se separó de PV desde la semana 1 y la distancia creció hasta el 2-dic; el salto del 4-dic (+83 h) acerca EV a PV (SPI de 0,15 a 0,65). Para terminar el plan quedan 110 h de valor por ganar (nube, LLM y reglas, chat con datos almacenados, pruebas y demo) en 12 días y con una capacidad de ≈ 61 h: las tres líneas no convergen antes del 16-dic sin un recorte de alcance aprobado (sección 5).

---

## 4. Seguimiento semanal (tabla de indicadores por corte)

**Semáforo.** SPI y CPI: 🟢 ≥ 0,95 · 🟡 0,85–0,94 · 🔴 < 0,85. SV y CV toman el color de su índice. TCPI: 🟢 ≤ 1,0 · 🟡 ≤ 1,2 · 🔴 > 1,2. **Regla de acción:** si SPI o CPI < 0,90 hay al menos una acción correctiva específica.

**Fórmulas.** SV = EV − PV · CV = EV − AC · SPI = EV / PV · CPI = EV / AC · EAC = BAC / CPI · ETC = EAC − AC · VAC = BAC − EAC · TCPI = (BAC − EV) / (BAC − AC). Como referencia de realismo se muestra también EAC₂ = AC + (BAC − EV) (el sobrecosto fue puntual). Cuando CPI = 0 (EV = 0), EAC = BAC / CPI **no está definido**; en ese caso se usa EAC₂.

### Corte S1 — 1-nov-2026

| Indicador | Fórmula | Cálculo | Valor | Semáforo |
|---|---|---|---:|:--:|
| BAC | fijo | — | 215 h | — |
| PV | % plan × BAC | 25,1 % × 215 | **53,9 h** | — |
| EV | Σ horas de actividades aceptadas | ninguna aceptada | **0,0 h** | — |
| AC | horas reportadas acumuladas | Σ horas hasta el corte | **23,0 h** | — |
| SV | EV − PV | 0,0 − 53,9 | −53,9 h | 🔴 |
| CV | EV − AC | 0,0 − 23,0 | −23,0 h | 🔴 |
| SPI | EV / PV | 0,0 / 53,9 | **0,00** | 🔴 |
| CPI | EV / AC | 0,0 / 23,0 | **0,00** | 🔴 |
| EAC | BAC / CPI | CPI = 0 → no definido; EAC₂ = AC + (BAC − EV) = 23,0 + (215 − 0) | 238 h (EAC₂) | — |
| ETC | EAC₂ − AC | 238 − 23,0 | 215 h | — |
| VAC | BAC − EAC₂ | 215 − 238 | −23 h | — |
| TCPI | (BAC − EV) / (BAC − AC) | (215 − 0,0) / (215 − 23,0) | 1,12 | 🟡 |

- **Causa concreta del atraso / sobrecosto:** En la semana se reportaron 23 h. La línea base no estaba aprobada: la propuesta de cronograma y presupuesto se abrió el 1-nov (PR #5) y solo se mezcló el 9-nov. La decisión sobre el MQ-135 (A01) seguía abierta: el propio cronograma del 1-nov pedía «resolver la discrepancia del MQ-135». El primer commit del firmware es del 13-nov (se mezcló en `main` el 18-nov). EV = 0 aunque el plan ya cargaba 53,9 h (25 % del BAC) en esta semana, concentradas en hardware (A01–A06).
- **Clasificación:** SPI 0,00 🔴 · CPI 0,00 🔴 → ambos < 0,90: se exige acción correctiva.
- **Acción correctiva:** Congelar formalmente la línea base v1.0 por actividades, con fecha y registro de cambios (sección 6), y empezar a registrar las horas cada día desde el 3-dic (CA-1).
- **Responsable / fecha:** Daniel Gómez / Jorman Botero · 3-dic

### Corte S2 — 8-nov-2026

| Indicador | Fórmula | Cálculo | Valor | Semáforo |
|---|---|---|---:|:--:|
| BAC | fijo | — | 215 h | — |
| PV | % plan × BAC | 29,3 % × 215 | **63,0 h** | — |
| EV | Σ horas de actividades aceptadas | ninguna aceptada | **0,0 h** | — |
| AC | horas reportadas acumuladas | Σ horas hasta el corte | **49,0 h** | — |
| SV | EV − PV | 0,0 − 63,0 | −63,0 h | 🔴 |
| CV | EV − AC | 0,0 − 49,0 | −49,0 h | 🔴 |
| SPI | EV / PV | 0,0 / 63,0 | **0,00** | 🔴 |
| CPI | EV / AC | 0,0 / 49,0 | **0,00** | 🔴 |
| EAC | BAC / CPI | CPI = 0 → no definido; EAC₂ = AC + (BAC − EV) = 49,0 + (215 − 0) | 264 h (EAC₂) | — |
| ETC | EAC₂ − AC | 264 − 49,0 | 215 h | — |
| VAC | BAC − EAC₂ | 215 − 264 | −49 h | — |
| TCPI | (BAC − EV) / (BAC − AC) | (215 − 0,0) / (215 − 49,0) | 1,30 | 🔴 |

- **Causa concreta del atraso / sobrecosto:** En la semana se reportaron 26 h. Sin cambios de fondo: los PR #5 (cronograma y presupuesto) y #6 (calidad) se mezclaron recién el 9-nov; las actividades de hardware y dataset siguen sin evidencia aceptada. El plan de esta semana era A07.1 (sesiones de datos) y no había dataset.
- **Clasificación:** SPI 0,00 🔴 · CPI 0,00 🔴 → ambos < 0,90: se exige acción correctiva.
- **Acción correctiva:** Priorizar la ruta crítica de la demo (A03 y dataset aceptado) antes que historial y chatbot, como ya prevé el plan de R-08 (CA-2).
- **Responsable / fecha:** Daniel Gómez · 4-dic

### Corte S3 — 15-nov-2026

| Indicador | Fórmula | Cálculo | Valor | Semáforo |
|---|---|---|---:|:--:|
| BAC | fijo | — | 215 h | — |
| PV | % plan × BAC | 33,5 % × 215 | **72,0 h** | — |
| EV | Σ horas de actividades aceptadas | 4 | **4,0 h** | — |
| AC | horas reportadas acumuladas | Σ horas hasta el corte | **81,0 h** | — |
| SV | EV − PV | 4,0 − 72,0 | −68,0 h | 🔴 |
| CV | EV − AC | 4,0 − 81,0 | −77,0 h | 🔴 |
| SPI | EV / PV | 4,0 / 72,0 | **0,06** | 🔴 |
| CPI | EV / AC | 4,0 / 81,0 | **0,05** | 🔴 |
| EAC | BAC / CPI | 215 / 0,05 | 4354 h | — |
| ETC | EAC − AC | 4354 − 81,0 | 4273 h | — |
| VAC | BAC − EAC | 215 − 4354 | −4139 h | — |
| TCPI | (BAC − EV) / (BAC − AC) | (215 − 4,0) / (215 − 81,0) | 1,57 | 🔴 |

Referencia: EAC₂ = 81,0 + (215 − 4,0) = 292 h (VAC₂ = −77 h).

- **Causa concreta del atraso / sobrecosto:** En la semana se reportaron 32 h. A01 se aceptó el 9-nov (acta, presupuesto y cronograma coinciden en el MQ-135), pero el firmware abrió su PR #9 el 13-nov y esperó 5 días para ser mezclado; el PR #7 (seguimiento) sigue abierto desde el 10-nov. Es un cuello de botella de **revisión**, no de trabajo: el valor existe pero no está aceptado.
- **Clasificación:** SPI 0,06 🔴 · CPI 0,05 🔴 → ambos < 0,90: se exige acción correctiva.
- **Acción correctiva:** Revisar cada Pull Request en ≤ 48 h y limitar el trabajo en curso a 4 actividades (CA-5).
- **Responsable / fecha:** Edward Pinto · 3-dic

### Corte S4 — 22-nov-2026

| Indicador | Fórmula | Cálculo | Valor | Semáforo |
|---|---|---|---:|:--:|
| BAC | fijo | — | 215 h | — |
| PV | % plan × BAC | 46,8 % × 215 | **100,7 h** | — |
| EV | Σ horas de actividades aceptadas | 4 + 14 | **18,0 h** | — |
| AC | horas reportadas acumuladas | Σ horas hasta el corte | **113,0 h** | — |
| SV | EV − PV | 18,0 − 100,7 | −82,7 h | 🔴 |
| CV | EV − AC | 18,0 − 113,0 | −95,0 h | 🔴 |
| SPI | EV / PV | 18,0 / 100,7 | **0,18** | 🔴 |
| CPI | EV / AC | 18,0 / 113,0 | **0,16** | 🔴 |
| EAC | BAC / CPI | 215 / 0,16 | 1350 h | — |
| ETC | EAC − AC | 1350 − 113,0 | 1237 h | — |
| VAC | BAC − EAC | 215 − 1350 | −1135 h | — |
| TCPI | (BAC − EV) / (BAC − AC) | (215 − 18,0) / (215 − 113,0) | 1,93 | 🔴 |

Referencia: EAC₂ = 113,0 + (215 − 18,0) = 310 h (VAC₂ = −95 h).

- **Causa concreta del atraso / sobrecosto:** En la semana se reportaron 32 h. A02 se aceptó el 18-nov (PR #9 y #11: firmware y «sensor listo para crear el dataset»). El dataset empezó el 19-nov, tres semanas después de lo planeado (A07.1 debía empezar el 30-oct). A03 (envío a backend) no empezó y la guía de etiquetado (A05) no existe en `main`.
- **Clasificación:** SPI 0,18 🔴 · CPI 0,16 🔴 → ambos < 0,90: se exige acción correctiva.
- **Acción correctiva:** Empezar de inmediato A03 (envío a la nube) y la guía de etiquetado E1–E4 (A05), y pasar el frontend a quienes no tienen carga en el tablero (CA-2 y CA-3).
- **Responsable / fecha:** Daniel Gómez · 3-dic

### Corte S5 — 29-nov-2026

| Indicador | Fórmula | Cálculo | Valor | Semáforo |
|---|---|---|---:|:--:|
| BAC | fijo | — | 215 h | — |
| PV | % plan × BAC | 66,2 % × 215 | **142,3 h** | — |
| EV | Σ horas de actividades aceptadas | 4 + 14 | **18,0 h** | — |
| AC | horas reportadas acumuladas | Σ horas hasta el corte | **156,0 h** | — |
| SV | EV − PV | 18,0 − 142,3 | −124,3 h | 🔴 |
| CV | EV − AC | 18,0 − 156,0 | −138,0 h | 🔴 |
| SPI | EV / PV | 18,0 / 142,3 | **0,13** | 🔴 |
| CPI | EV / AC | 18,0 / 156,0 | **0,12** | 🔴 |
| EAC | BAC / CPI | 215 / 0,12 | 1863 h | — |
| ETC | EAC − AC | 1863 − 156,0 | 1707 h | — |
| VAC | BAC − EAC | 215 − 1863 | −1648 h | — |
| TCPI | (BAC − EV) / (BAC − AC) | (215 − 18,0) / (215 − 156,0) | 3,34 | 🔴 |

Referencia: EAC₂ = 156,0 + (215 − 18,0) = 353 h (VAC₂ = −138 h).

- **Causa concreta del atraso / sobrecosto:** En la semana se reportaron 43 h. EV no se mueve: los archivos del dataset del 19 al 29-nov están en los PR #12 (abierto el 19-nov) y #13 (29-nov), todavía sin revisar. Parte de esas horas fueron sesiones de medición (archivos del 23 al 29-nov) que aún no están aceptadas. Además, el modelo (A09–A10) y el LLM (A11) estaban planificados y no pueden empezar sin dataset aceptado ni guía de etiquetado.
- **Clasificación:** SPI 0,13 🔴 · CPI 0,12 🔴 → ambos < 0,90: se exige acción correctiva.
- **Acción correctiva:** Mezclar los PR del dataset esta semana (CA-5), abrir la reunión diaria de 10 min con el tablero (CA-4) y fijar la ruta crítica (CA-2).
- **Responsable / fecha:** Daniel Gómez / Edward Pinto · 3-dic

### Corte S6 parcial — 2-dic-2026

| Indicador | Fórmula | Cálculo | Valor | Semáforo |
|---|---|---|---:|:--:|
| BAC | fijo | — | 215 h | — |
| PV | % plan × BAC | 69,8 % × 215 | **150,0 h** | — |
| EV | Σ horas de actividades aceptadas | 4 + 14 + 4 | **22,0 h** | — |
| AC | horas reportadas acumuladas | Σ horas hasta el corte | **189,0 h** | — |
| SV | EV − PV | 22,0 − 150,0 | −128,0 h | 🔴 |
| CV | EV − AC | 22,0 − 189,0 | −167,0 h | 🔴 |
| SPI | EV / PV | 22,0 / 150,0 | **0,15** | 🔴 |
| CPI | EV / AC | 22,0 / 189,0 | **0,12** | 🔴 |
| EAC | BAC / CPI | 215 / 0,12 | 1847 h | — |
| ETC | EAC − AC | 1847 − 189,0 | 1658 h | — |
| VAC | BAC − EAC | 215 − 1847 | −1632 h | — |
| TCPI | (BAC − EV) / (BAC − AC) | (215 − 22,0) / (215 − 189,0) | 7,42 | 🔴 |

Referencia: EAC₂ = 189,0 + (215 − 22,0) = 382 h (VAC₂ = −167 h).

- **Causa concreta del atraso / sobrecosto:** En la semana se reportaron 33 h. Los PR #12 y #13 se mezclaron el 2-dic (A06 aceptada, +4 h). A07, A08 y toda la cadena posterior (A09–A15) siguen en cero y se acumula trabajo para la última quincena: R-17 (concentración del trabajo entre el 3 y el 16-dic) está materializándose.
- **Clasificación:** SPI 0,15 🔴 · CPI 0,12 🔴 → ambos < 0,90: se exige acción correctiva.
- **Acción correctiva:** Plan de recuperación completo, CA-1 a CA-6 (sección 5): CR-01 de recorte de alcance al docente, repartir la carga y revisar cada PR en ≤ 48 h.
- **Responsable / fecha:** Daniel Gómez · 3 a 5-dic (ver sección 5)

### Corte S6 cierre 4-dic — 4-dic-2026

| Indicador | Fórmula | Cálculo | Valor | Semáforo |
|---|---|---|---:|:--:|
| BAC | fijo | — | 215 h | — |
| PV | % plan × BAC | 74,6 % × 215 | **160,3 h** | — |
| EV | Σ horas de actividades aceptadas | 4 + 14 + 14 + 4 + 4 + 14 + 26 + 12 + 13 | **105,0 h** | — |
| AC | horas reportadas acumuladas | Σ horas reportadas hasta el 2-dic (faltan las del 3 y 4-dic) | **≥ 189,0 h†** | — |
| SV | EV − PV | 105,0 − 160,3 | −55,3 h | 🔴 |
| CV | EV − AC | 105,0 − 189,0 | −84,0 h | 🔴 |
| SPI | EV / PV | 105,0 / 160,3 | **0,65** | 🔴 |
| CPI | EV / AC | 105,0 / 189,0 | **≤ 0,56†** | 🔴 |
| EAC | BAC / CPI | 215 / 0,56 | 387 h | — |
| ETC | EAC − AC | 387 − 189,0 | 198 h | — |
| VAC | BAC − EAC | 215 − 387 | −172 h | — |
| TCPI | (BAC − EV) / (BAC − AC) | (215 − 105,0) / (215 − 189,0) | 4,23 | 🔴 |

Referencia: EAC₂ = 189,0 + (215 − 105,0) = 299 h (VAC₂ = −84 h).

† El AC de este corte incluye solo las horas reportadas en KAN-31 hasta el 2-dic: las horas trabajadas el 3 y 4-dic (entre ellas las de los PR #16 a #20) todavía no se han registrado. El AC real es mayor, así que el CPI real es menor que el mostrado y el EAC, el ETC, el VAC y el TCPI son provisionales. El SPI no depende de las horas.

- **Causa concreta del atraso / sobrecosto:** Entre el 3 y el 4-dic todavía no hay horas registradas (AC provisional). El 4-dic se mezclaron cuatro PR, todos con dos aprobaciones de revisores distintos del autor: el #16 (cuaderno del modelo clasificador; A09 y A10), el #17 (interfaz web en React; A13 y A14), el #19 (firmware con publicación por MQTT con TLS, como submódulo; A03) y el #20 (script de concordancia y etiquetas de dos etiquetadores, kappa 0,895; A08): el EV sube de 22 a 105 h en dos días. Siguen sin valor la prueba continua de 7 días (A04), la guía de etiquetado validada por el bodeguero (A05), el seguimiento diario del dataset (A07), el LLM y las reglas (A11–A12) y el chat con datos almacenados (A15). El valor llegó a `main` recién el 4-dic, por eso los cortes anteriores no lo registran.
- **Clasificación:** SPI 0,65 🔴 · CPI 0,56 🔴 → ambos < 0,90: se exige acción correctiva.
- **Acción correctiva:** Registrar en KAN-31 las horas del 3 y 4-dic para completar el AC; seguir la ruta crítica recortada de CA-2 (A11–A12, A15, A16–A18), validar la guía con el bodeguero (A05) y mantener la revisión de PR en ≤ 48 h (CA-5).
- **Responsable / fecha:** Daniel Gómez / Jorman Botero · 5-dic

---

## 5. Acciones correctivas y plan de recuperación

Estado de partida (4-dic): quedan **110 h** de valor por ganar y 12 días hasta el 16-dic, pero del BAC solo restan como máximo **26 h** (TCPI ≥ 4,23†). La capacidad también es limitada: al ritmo reciente (36 h/semana, promedio de S3–S5) caben ≈ 61 h hasta el 16-dic, mientras que terminar todo el plan exigiría ≈ 64 h/semana (1,8 veces el ritmo actual). Aun con eficiencia perfecta (CPI = 1) el EV final llegaría a ≈ 166 h (77 % del BAC). Como la fecha está fijada por el curso, la única salida es **recortar alcance y trabajar distinto**: terminar menos actividades, pero terminadas y aceptadas.

| ID | Acción correctiva (específica) | Tipo | Responsable | Fecha | Cómo se verifica |
|---|---|---|---|---|---|
| CA-1 | Registrar las horas **cada día** por persona y por actividad en una hoja compartida; cerrar los viernes (riesgo R-19, que ya se materializó: el AC de este reporte es una aproximación reportada por cada integrante). | Forma de trabajar | Jorman Botero | desde 3-dic | AC del corte S6 y S7 medido, no recordado |
| CA-2 | **Congelar la ruta crítica de la demo** y recortar lo demás (plan de R-08): 1) A11–A12 LLM y reglas, 2) A15 asistente con datos almacenados (10 preguntas mínimas, RF29), 3) A16–A18 pruebas y demo, 4) validación de la guía por el bodeguero (A05). El envío por MQTT (A03), el modelo (A09–A10), el dashboard, el historial y el informe de concordancia (A08) ya se aceptaron el 4-dic. Registrar el nuevo BAC en el control de cambios (sección 6). | Recortar alcance | Daniel Gómez (aprueba el docente) | 4-dic | CR-01 aprobado y BAC revisado antes del 5-dic |
| CA-3 | **Asignar cada actividad pendiente a una persona con fecha** en el tablero (cada tarea ligada a A01–A18) y rebalancear la carga entre los seis integrantes, de modo que ninguno concentre el trabajo crítico de la demo. | Reasignar | Daniel Gómez | 3-dic | Cada actividad de la ruta crítica con responsable y fecha en el tablero |
| CA-4 | Reunión diaria de 10 min y semanal de 30 min con el tablero (SPI/CPI al día); disparador de R-08: SPI < 0,90 o un paquete 5 días sin avance. | Forma de trabajar | Daniel Gómez | desde 3-dic | Acta de cada reunión en el repositorio |
| CA-5 | **Revisar cada Pull Request en ≤ 48 h** y limitar el trabajo en curso a 4 actividades: los PR #12 y #7 esperaron 13 y 22 días, y mientras tanto el valor no contó como aceptado. | Forma de trabajar | Edward Pinto (merge) | 3-dic | Edad máxima de PR abierto ≤ 2 días |
| CA-6 | **Cambio de alcance CR-01:** reconocer el dataset transversal ya recolectado (54 bananos, 301 lecturas, 4 etapas) como base de A06–A08, y exigir a cambio la validación de la guía de etiquetado por el bodeguero (A05); el doble etiquetado con kappa ya se aceptó (A08). Si el patrocinador lo aprueba, el EV de A07/A08 se reconoce **desde la fecha de aprobación**, no hacia atrás. | Recortar alcance | Daniel Gómez / Edward Pinto (aprueba el docente) | 5-dic | Acta de aprobación en el repositorio |

### Qué cabe en la capacidad que queda

Orden de prioridad de CA-2 sobre las actividades aún no aceptadas, con las horas de la línea base y una capacidad de ≈ 61 h hasta el 16-dic (supuesto: se mantiene el ritmo de S3–S5). Las horas de la línea base son las del plan original; el CR-01 debe reducir el alcance dentro de cada actividad para que la ruta crítica quepa.

| Prioridad | Actividad | Horas | Acumulado (h) | ¿Cabe? |
|---:|---|---:|---:|:-:|
| 1 | A05 Protocolo y guía visual de etiquetado E1–E4 | 6 | 6 | ✅ |
| 2 | A11 Tabla de contexto, LLM y reglas | 20 | 26 | ✅ |
| 3 | A12 Integrar clasificador y decisión comercial (H4) | 10 | 36 | ✅ |
| 4 | A18 Demostración de punta a punta y entrega (H5) | 3 | 39 | ✅ |
| 5 | A15 Chatbot y consultas sobre datos almacenados | 20 | 59 | ✅ |
| 6 | A16 Pruebas de integración y aceptación | 8 | 67 | ⛔ recortar o mover |
| 7 | A17 README, configuración, evidencias y demostración | 9 | 76 | ⛔ recortar o mover |
| 8 | A07.3 Completar el seguimiento y cerrar el dataset (16 → 18-nov) | 4 | 80 | ⛔ recortar o mover |
| 9 | A04 Prueba de transmisión continua de 7 días | 8 | 88 | ⛔ recortar o mover |

---

## 6. Control de cambios de la línea base

La línea base **no se modifica porque el proyecto se atrasó**; solo cambia con un cambio de alcance aprobado y registrado.

| Versión | Fecha | Cambio | Motivo | Aprobó | Estado |
|---|---|---|---|---|---|
| v1.0 | al mezclar este documento | Línea base por actividades A01–A18 sobre el cronograma y presupuesto del PR #5 (9-nov); A07 dividida en 13 + 9 + 4 h (el total no cambia) | Que 0/100 no genere un SPI artificialmente bajo | Equipo (revisión del PR de este documento) | Vigente |
| CR-01 | 2-dic-2026 | Reconocimiento del dataset transversal (A07 = captura de 54 bananos con doble etiquetado) | El seguimiento diario de 25 bananos no se hizo; los datos se recolectaron con otro diseño | Se incorpora en CR-02 | Absorbido por CR-02 |
| **v2.0 (CR-02)** | 5-dic-2026 | Incluye CR-01. Agrega A19 (+10 h), A20 (+16 h) y A21 (+8 h), reprograma A04, A05, A11, A12 y A15 y redefine A03, A04, A05 y A12. BAC 215 → 249 h. No se elimina ninguna actividad. Detalle en `Cronograma.md` v2.0 y en §9 | El cronograma v1 no reflejaba el trabajo real (nube y backend) y sus fechas ya no eran alcanzables | Edward Pinto (patrocinador según la RACI) y Daniel Gómez (gerente), al aprobar el PR; se informa al docente | **Vigente desde la fusión del PR** |

Los cortes S1 a S6 (hasta el 4-dic) se calcularon con la v1.0 y no se modifican. Desde el 5-dic se usa la v2.0 (§9). La línea base no se cambió para mejorar el semáforo: cambió porque el alcance real cambió. Por eso los cortes anteriores conservan su rojo.

---

## 7. Reporte ejecutivo final del seguimiento

Cierre del seguimiento al **9-dic-2026** (fin del sprint 3), el último corte con todas las horas registradas. El docente adelantó la sustentación final del 16 al **10-dic**: las pruebas de aceptación, el ensayo y la demo (A16–A18) se hicieron ese día, y la prueba continua de 7 días (A04, 8 h) no alcanzó a completarse, así que no suma valor ganado. Con el pronóstico de §7.2, el proyecto cierra en ≈ 266–268 h frente a un BAC v2 de 249 h.

### 7.1 Evolución de SPI y CPI semana a semana

| Corte | PV | EV | AC | SPI | CPI | Semáforo SPI | Semáforo CPI | Lectura |
|---|---:|---:|---:|---:|---:|:--:|:--:|---|
| S1 (1-nov) | 53,9 | 0,0 | 23,0 | 0,00 | 0,00 | 🔴 | 🔴 | Sin valor aceptado; la semana cargada del plan no avanzó. |
| S2 (8-nov) | 63,0 | 0,0 | 49,0 | 0,00 | 0,00 | 🔴 | 🔴 | Sin cambios; la línea base aún se estaba cerrando. |
| S3 (15-nov) | 72,0 | 4,0 | 81,0 | 0,06 | 0,05 | 🔴 | 🔴 | Primer valor (A01), pero el esfuerzo no se convierte en entregables aceptados. |
| S4 (22-nov) | 100,7 | 18,0 | 113,0 | 0,18 | 0,16 | 🔴 | 🔴 | Mejor SPI del periodo gracias a A02; sigue en rojo. |
| S5 (29-nov) | 142,3 | 18,0 | 156,0 | 0,13 | 0,12 | 🔴 | 🔴 | EV plana mientras PV sigue subiendo: el SPI cae. |
| S6 parcial (2-dic) | 150,0 | 22,0 | 189,0 | 0,15 | 0,12 | 🔴 | 🔴 | Sube A06; el AC ya consume casi todo el BAC sin cubrir ML, LLM ni dashboard. |
| S6 cierre 4-dic (4-dic) | 160,3 | 105,0 | ≥ 189,0† | 0,65 | ≤ 0,56† | 🔴 | 🔴 | Salto de EV (+83 h) con el envío por MQTT (A03), el informe de concordancia (A08), el modelo (A09–A10) y la interfaz (A13–A14): SPI y CPI mejoran, siguen en rojo; el CPI es una cota superior hasta registrar las horas del 3 y 4-dic. |
| S6c 5-dic, **línea base v2** | 141,0 | 131,0 | ≥ 189,0† | 0,93 | ≤ 0,69† | 🟡 | 🔴 | Replanificación CR-02 (§9). El SPI pasa a ámbar porque el plan ahora refleja el trabajo real y el dataset (A07) se acepta con el cambio de alcance. El costo sigue en rojo. |
| **S6 cierre 6-dic**, v2 | 158,1 | 141,0 | 217,0 | 0,89 | 0,65 | 🟡 | 🔴 | Se mezclan el CR-02 (A07) y la evidencia de la nube (A19). Primer corte con AC real completo: el CPI muestra el costo hundido de noviembre. |
| **S7 parcial 9-dic**, v2 | 225,6 | 221,0 | 237,7 | **0,98** | **0,93** | 🟢 | 🟡 | El sprint se completa: A15 (7-dic), A11, A12, A20, A21 y A05 (9-dic). Primer corte en verde y primer CPI fuera del rojo. |

† El AC de este corte incluye solo las horas reportadas en KAN-31 hasta el 2-dic: las horas trabajadas el 3 y 4-dic (entre ellas las de los PR #16 a #20) todavía no se han registrado. El AC real es mayor, así que el CPI real es menor que el mostrado y el EAC, el ETC, el VAC y el TCPI son provisionales. El SPI no depende de las horas.

**Corrección del † con las horas ya registradas (los cortes no se recalculan):** con las horas del 3 al 5-dic (KAN-60), el AC real fue 204,5 h al 4-dic y 211,0 h al 5-dic. Con esos valores, el CPI del 4-dic habría sido 105 / 204,5 = 0,51 y el del 5-dic 131 / 211 = 0,62, los dos en rojo como ya se reportó.

**Tendencia con la línea base v2:** el SPI pasó de 0,89 🟡 el 6-dic a **0,98 🟢** el 9-dic, y el CPI de 0,65 🔴 a **0,93 🟡**. Es la primera vez en el proyecto que un corte sale en verde. La causa es que el sprint se organizó en tareas pequeñas con criterio de aceptación (etiquetas `evm-Axx` en Jira) y PR revisados el mismo día.

**Tendencia con la línea base v1 (S1 a S6):** SPI y CPI estuvieron en rojo en todos los cortes. El SPI subió de 0 a un máximo provisional en S4, volvió a caer en S5 porque el plan siguió avanzando (de 100,7 a 142,3 h) mientras el EV quedó plano, y **mejora con el salto del 4-dic**, de 0,15 a 0,65. El CPI fue 0,05 en S3, 0,16 en S4, 0,12 en S5, 0,12 en S6 parcial, 0,56 en S6 cierre 4-dic; durante cinco semanas la causa común fue que las horas trabajadas no llegaban a ser entregables aceptados, y el 4-dic empezaron a convertirse (el CPI del 4-dic es una cota superior mientras no se registren las horas del 3 y 4-dic).

### 7.2 EAC final frente al BAC

| Método | Fórmula | Cálculo | EAC (h) | VAC = BAC − EAC (h) | Lectura |
|---|---|---|---:|---:|---|
| EAC₁ (tendencia de eficiencia) | BAC / CPI | 215 / 0,56 | ≥ 387† | ≤ −172† | Cota alta, poco realista: supone que la ineficiencia actual se mantiene todo el proyecto. |
| EAC₂ (sobrecosto puntual) | AC + (BAC − EV) | 189,0 + (215 − 105,0) | ≥ 299† | ≤ −84† | Cota baja: lo que falta se hace tal como se planeó. |

**EAC final comparado con el BAC:** en el mejor caso (EAC₂) el proyecto costaría **al menos 299 h frente a un BAC de 215 h** (39 % por encima). Esto no es alcanzable en el tiempo que queda: el cuello de botella es la capacidad (61 h hasta el 16-dic), no el presupuesto. Por eso el pronóstico realista es **cumplir solo la ruta crítica recortada** (CA-2) y reportar el resto como alcance no entregado. TCPI ≥ 4,23† 🔴: se exigiría una eficiencia de al menos 4,23 veces la planeada para cerrar en el BAC; con un TCPI mayor que 1,2 se considera casi imposible.

**EAC al 9-dic con la línea base v2:**

| Método | Fórmula | Cálculo | EAC (h) | VAC = BAC − EAC (h) |
|---|---|---|---:|---:|
| EAC₁ (tendencia de eficiencia) | BAC / CPI | 249 / 0,930 | 267,8 | −18,8 |
| EAC₂ (sobrecosto puntual) | AC + (BAC − EV) | 237,7 + (249 − 221) | 265,7 | −16,7 |

Los dos métodos coinciden en **≈ 266–268 h**: el proyecto terminará unas 17–19 h (7–8 %) por encima del BAC v2 y unas 51–53 h (24–25 %) por encima del BAC v1 de 215 h. Este EAC reemplaza al de ≥ 299–387 h del 4-dic, porque el ritmo del sprint 3 fue mucho más eficiente. El TCPI frente al BAC es 2,48 🔴, así que cerrar en 249 h ya no es posible. Frente al EAC, el TCPI es 28 / 30,1 = 0,93, que sí es alcanzable si el equipo mantiene la eficiencia del sprint.

### 7.3 Lecciones aprendidas del seguimiento con EVM

1. **La línea base se aprobó tarde.** El cronograma y el presupuesto se mezclaron el 9-nov (PR #5), dos semanas después de empezar a ejecutar, y la línea base por actividades solo se formaliza con este documento. Los cortes S1 y S2 se midieron contra un plan que el equipo todavía no había cerrado. *Para la próxima:* aprobar y congelar la línea base **antes** del primer día de ejecución.
2. **El costo real se registró tarde y de memoria.** El riesgo R-19 se identificó, pero no se llevó el registro desde la primera semana; el AC de este reporte son aproximaciones de cada integrante. *Para la próxima:* una hoja compartida de horas diaria desde el día 1.
3. **La regla 0/100 evidenció algo que el porcentaje de avance «a ojo» habría ocultado:** 54 bananos medidos y un firmware funcionando no equivalen a un dataset aceptado ni a un modelo, y hasta el 2-dic 189 h de esfuerzo solo habían producido 22 h de valor aceptado. Dividir A07 en tres tramos lo hizo más visible; cuando el modelo y la interfaz se revisaron y aceptaron el 4-dic, el valor subió a 105 h.
4. **Un cambio de diseño sin control de cambios distorsiona el EV.** El dataset se recolectó con otro diseño (una medición por banano) sin registrar el cambio; por eso hay trabajo real que no aparece como valor ganado. *Para la próxima:* cualquier cambio de protocolo pasa por un CR antes de ejecutarse.
5. **La revisión de Pull Requests fue el cuello de botella más medible:** el PR #12 esperó 13 días y el #7 22. Valor producido pero sin aceptar no cuenta. *Para la próxima:* revisión en ≤ 48 h y límite de trabajo en curso.
6. **Las horas de las dos primeras semanas (49 h) no produjeron ninguna actividad aceptada.** No estaba definido qué debía quedar terminado y aceptado cada semana. *Para la próxima:* cada semana se acuerda qué actividades deben quedar cerradas, con su criterio de aceptación a la vista.
7. **El SPI es una alarma temprana solo si se mide cada semana.** El semáforo en rojo desde S1 habría activado el disparador de R-08 (SPI < 0,90) desde el 1-nov y adelantado el plan de recorte más de un mes.
8. **Integrar el valor al final distorsiona el seguimiento semanal.** El modelo, la interfaz, el envío por MQTT y el informe de concordancia (83 h) solo llegaron a `main` el 4-dic, así que los cortes de S1 a S6 parcial no los veían. *Para la próxima:* integrar en `main` por incrementos pequeños cada semana, para que el EV refleje el avance real a tiempo.
9. **Registrar las horas por día hizo real el CPI.** Hasta el 4-dic el AC era una cota (†) porque las horas se recordaban por semana. Desde el 3-dic cada persona anota sus horas por día en KAN-60, y el corte del 9-dic es el primero sin †. *Para la próxima:* registro diario desde el primer día (CA-1 y CA-8).
10. **Las validaciones de expertos se pidieron tarde.** La guía de etiquetado (A05) y la tabla de contexto (RF19) dependían solo de un mensaje al bodeguero y al cliente, que respondieron en minutos el 9-dic. La guía debía validarse antes de etiquetar. *Para la próxima:* pedir las validaciones externas al inicio, porque son baratas y desbloquean EV.
11. **La evidencia de aceptación también es trabajo.** El backend (A20) y la prueba de punta a punta (A21) funcionaban desde el 7–8 dic, pero solo cuentan desde el 9-dic, cuando las capturas y la prueba de paridad llegaron a `main` (PR #29). *Para la próxima:* definir en cada criterio de aceptación qué evidencia se sube (captura, CSV o informe) y subirla en el mismo PR del código.
12. **El CPI acumulado arrastra el pasado; el CPI semanal engaña.** En la semana 6–9 dic se ganaron 116 h de EV con 26,7 h registradas (CPI semanal 4,34), porque se aceptó trabajo hecho en semanas anteriores (dataset y nube). Por eso el indicador que se reporta es el acumulado (0,93), y el semanal solo se usa para ver la tendencia.

---

## 8. Datos, reproducibilidad y limitaciones

### 8.1 Horas reales reportadas por semana

Cada integrante reportó sus horas aproximadas dedicadas al proyecto (sin contar la redacción de entregables de la materia) en la tarea **KAN-31** del tablero de Jira. El detalle por persona está en `evm/datos/horas_reales.csv`.

| Semana | Integrantes que reportaron | AC semanal (h) | AC acumulado (h) |
|---|:-:|---:|---:|
| S1 | 6 de 6 | 23,0 | 23,0 |
| S2 | 6 de 6 | 26,0 | 49,0 |
| S3 | 6 de 6 | 32,0 | 81,0 |
| S4 | 6 de 6 | 32,0 | 113,0 |
| S5 | 6 de 6 | 43,0 | 156,0 |
| S6 parcial | 6 de 6 | 33,0 | 189,0 |
| S6 cierre 4-dic | 0 de 6 | sin registrar | ≥ 189,0† |
| 3 al 5-dic (KAN-60) | 6 de 6 | 22,0 | 211,0 |
| S6 cierre (6-dic, KAN-60) | 6 de 6 | 6,0 | 217,0 |
| S7 parcial (7 al 9-dic, KAN-60) | 6 de 6 | 20,7 | **237,7** |

Desde el 3-dic las horas se registran **por persona y por día** en los comentarios de la tarea KAN-60 de Jira. Están copiadas en `evm/datos/horas_reales_v2.csv` (detalle en §10.2).


† El AC de este corte incluye solo las horas reportadas en KAN-31 hasta el 2-dic: las horas trabajadas el 3 y 4-dic (entre ellas las de los PR #16 a #20) todavía no se han registrado. El AC real es mayor, así que el CPI real es menor que el mostrado y el EAC, el ETC, el VAC y el TCPI son provisionales. El SPI no depende de las horas. Las horas del 3 y 4-dic se agregan como filas `persona,S6B,horas` en `evm/datos/horas_reales.csv` y el script recalcula el corte.

### 8.2 Cómo se recalcula

```
python3 GESTION/Seguimiento/evm/calcular_evm.py --datos GESTION/Seguimiento/evm/datos --salida GESTION/Seguimiento/evm
```

El script recalcula PV (por día calendario), EV (por fecha de aceptación), AC y todos los indicadores, comprueba las identidades (SV = EV − PV, CV = EV − AC, EAC × CPI = BAC, PV final = BAC) y regenera `curva_S_Bananin.png` y `resultados.json`.

### 8.3 Limitaciones

- **AC aproximado:** son horas recordadas por cada integrante, no un registro continuo. Aumentan la incertidumbre del CPI, pero no cambian el sentido de la conclusión mientras el AC real no sea menor que el EV (105 h): el SPI no depende de las horas y está en rojo en todos los cortes.
- **Horas del 3 y 4-dic sin registrar:** el AC y el CPI del corte del 4-dic son provisionales (el AC real es mayor y el CPI real menor); no afectan al SPI ni al EV.
- **Criterio aplicado a A03, A08, A09–A14:** A09 y A10 se aceptan por el contenido del cuaderno del PR #16 (el criterio pide 2 modelos × 2 configuraciones; hay 7 modelos × 3 conjuntos de variables). A13 y A14 se aceptan por lo que implementa la interfaz del PR #17 (A14 sin descarga PDF; el criterio dice PDF/CSV). A03 se acepta con el criterio adaptado a MQTT con TLS (el criterio original habla de HTTPS): el envío en tiempo real y la reconexión están implementados y revisados (PR #19), pero no hay evidencia escrita de la prueba de 10 min sin WiFi. A08 se acepta porque el PR #20 aporta el script y las etiquetas de los dos etiquetadores; el informe se generó con ese script el 4-dic (`evm/datos/concordancia_informe.md`). La conexión de la interfaz con el backend y la base de datos no se incluye en el PR #17; A15 no se acepta porque depende de esa parte.
- **Criterio de aceptación por evidencia en `main`:** si existe trabajo terminado fuera del repositorio (por ejemplo una guía de etiquetado o un informe de kappa en otro lugar), aporta EV desde la fecha en que se publique y se revise.
- **Reparto de horas dentro de cada entregable:** los totales por entregable son los del cronograma; el reparto por actividad (A01–A18) es una decisión de este seguimiento.
- **Fuentes:** `Cronograma.md`, `Presupuesto.md`, `EDT_Bananin_criterios_RACI.md`, `Requisitos.md`, `Calidad.md`, `Riesgos_proyecto_Bananin.md`, historial de Pull Requests y commits del repositorio, y las horas reportadas por el equipo en la tarea KAN-31 de Jira.

---

## 9. Línea base v2 (CR-02, 5-dic) y proyección al cierre del sprint

### 9.1 Por qué se replanifica
El cronograma v1 se escribió el 9-nov y no incluía tres trabajos que el producto necesita y que el equipo hizo o tiene que hacer:
- llevar el receptor y la base de datos a la nube (A19, ya funcionando el 5-dic);
- construir el backend que conecta la base con la interfaz (A20);
- desplegarlo y probar de punta a punta (A21).

Además, el dataset se recolectó con otro diseño (CR-01) y las fechas de A04, A05, A11, A12 y A15 ya habían pasado. El CR-02 registra ese cambio de alcance y replanifica solo el trabajo restante. Las 9 actividades ya aceptadas quedan en la línea base con sus mismas horas.

### 9.2 Línea base v2 por actividad
| ID | Actividad | Inicio | Fin | Horas | Estado al 5-dic |
|---|---|---|---|---:|---|
| A01, A02, A03, A06, A08, A09, A10, A13, A14 | Aceptadas con la v1 (ver §2) | — | ≤ 4-dic | 105 | Aceptadas |
| A07 | Captura de 54 bananos y consolidación del dataset (CR-01) | 19-nov | 4-dic | 26 | Se acepta al aprobarse CR-02 |
| A19 | Despliegue en AWS del receptor y TimescaleDB (nueva) | 4-dic | 5-dic | 10 | Funciona; se acepta cuando su evidencia llegue a `main` (KAN-45) |
| A04 | Prueba de transmisión continua de 7 días en la nube | 6-dic | 12-dic | 8 | Por hacer |
| A05 | Confirmación del bodeguero de la guía de etiquetado | 6-dic | 9-dic | 6 | Por hacer |
| A11 | Tabla de contexto, compradores, reglas y decisión con LLM | 6-dic | 8-dic | 20 | Por hacer |
| A12 | Clasificador exportado, paridad en vivo y opciones de venta | 6-dic | 9-dic | 10 | Por hacer |
| A20 | Backend `bananin-api` y botón «Medir banano» (nueva) | 6-dic | 8-dic | 16 | Por hacer |
| A15 | Chat con datos almacenados (LLM) | 8-dic | 9-dic | 20 | Por hacer |
| A21 | Despliegue de la API y prueba de punta a punta (nueva) | 8-dic | 9-dic | 8 | Por hacer |
| A16 | Pruebas de integración y aceptación | 10-dic | 12-dic | 8 | Por hacer |
| A17 | README, configuración, evidencias y guion de la demo | 10-dic | 15-dic | 9 | Por hacer |
| A18 | Demostración de punta a punta y entrega (H5) | 16-dic | 16-dic | 3 | Por hacer |
| | **BAC v2** | | | **249** | |

Por entregable (v1 → v2): E1 40 → 50 · E2 40 → 40 · E3 40 → 40 · E4 30 → 46 · E5 25 → 25 · E6 20 → 20 · E7 20 → 28. El detalle con responsables y criterios está en `Cronograma.md` v2.0 y en `evm/datos/linea_base_v2.csv`.

### 9.3 PV acumulado con la v2 (h)
El PV se reparte en proporción a los días entre el inicio y el fin de cada actividad, igual que en la v1.

| 5-dic | 6-dic | 7-dic | 8-dic | **9-dic** | 10-dic | 11-dic | 12-dic | 13-dic | 14-dic | 15-dic | 16-dic |
|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| 141,0 | 158,1 | 175,3 | 206,4 | **225,6** | 230,9 | 236,2 | 241,5 | 243,0 | 244,5 | 246,0 | 249,0 |

### 9.4 Corte S6c (5-dic) con la línea base v2
El estado oficial del corte es el que rige al fusionarse el PR que aprueba el CR-02 (A07 aceptada). A19 suma 10 h más cuando su evidencia llegue a `main`.

| Indicador | Fórmula | Cálculo | Valor | Semáforo |
|---|---|---|---:|:--:|
| BAC | suma de la línea base v2 | — | 249 h | — |
| PV | Σ % planeado × horas | 105 + 26 + 10 | 141,0 h | — |
| EV | Σ horas de actividades aceptadas | 105 + 26 (A07) | 131,0 h | — |
| AC | horas reales registradas | KAN-31 hasta el 2-dic | ≥ 189,0 h† | — |
| SV | EV − PV | 131 − 141 | −10,0 h | 🟡 |
| CV | EV − AC | 131 − 189 | ≤ −58,0 h† | 🔴 |
| SPI | EV / PV | 131 / 141 | **0,93** | 🟡 |
| CPI | EV / AC | 131 / 189 | **≤ 0,69**† | 🔴 |
| EAC₁ | BAC / CPI | 249 / 0,693 | ≥ 359 h† | — |
| EAC₂ | AC + (BAC − EV) | 189 + (249 − 131) | ≥ 307 h† | — |
| ETC | EAC₁ − AC | 359 − 189 | ≥ 170 h† | — |
| VAC | BAC − EAC₁ | 249 − 359 | ≤ −110 h† | 🔴 |
| TCPI | (BAC − EV) / (BAC − AC) | (249 − 131) / (249 − 189) | ≥ 1,97† | 🔴 |

Con A19 en `main`: EV 141 h, SPI **1,00** 🟢, CPI ≤ 0,75† 🔴, TCPI ≥ 1,80† 🔴.
Si el CR-02 no se aprobara, el EV sería 105 h y el SPI 0,74 🔴.

† AC sin las horas del 3 al 5-dic (KAN-60). Con esas horas el CPI baja y el EAC y el TCPI suben.

**Causa y acción:** el SPI está en ámbar porque A19 tiene el despliegue funcionando, pero su evidencia aún no está en `main`. El CPI está en rojo porque se gastaron 189 h o más antes de que el valor llegara a `main`; es costo hundido y no se recupera esta semana. Las acciones del sprint están en §9.6.

### 9.5 Proyección al 9-dic (cierre del sprint)
**Esto es una proyección para planear, no un resultado.** El corte real del 9-dic se calcula con las aceptaciones y las horas que se registren.

| Escenario | Actividades aceptadas del 6 al 9-dic | EV al 9-dic | SPI = EV / 225,6 | Semáforo |
|---|---|---:|---:|:--:|
| Sprint completo | A05, A11, A12, A20, A15, A21 (+80 h) | 221 h | 0,98 | 🟢 |
| Sin chat ni despliegue | A05, A11, A12, A20 (+52 h) | 193 h | 0,86 | 🟡 |
| Solo decisión y clasificador | A11, A12 (+30 h) | 171 h | 0,76 | 🔴 |

Los tres escenarios suponen A07 y A19 ya aceptadas (141 h). A04 (7 días) termina el 12-dic y no aporta EV al 9-dic.

**CPI al 9-dic (sprint completo, EV 221 h):** depende de las horas reales.
- Verde (≥ 0,95) si el AC total ≤ 232,6 h, es decir, ≤ 43,6 h entre el 3 y el 9-dic para todo el equipo.
- Ámbar (≥ 0,85) si el AC ≤ 260 h, es decir, ≤ 71 h en ese periodo.
- Por encima de eso sigue en rojo. Lo más probable es que el CPI acumulado quede en ámbar o en rojo, aunque mejorando.

**CPI de la semana (6–9 dic)** = EV ganado en la semana ÷ horas de la semana = 80 h ÷ horas reales. Queda en verde si el equipo gasta ≤ 84 h en el sprint. Es el indicador que muestra si el ritmo actual ya es eficiente, sin el arrastre de las semanas anteriores.

### 9.6 Acciones correctivas del sprint (SPI o CPI < 0,90)
| # | Acción | Responsable | Cuándo | Qué indicador mueve |
|---|---|---|---|---|
| CA-7 | Subir hoy la evidencia de la nube a `main` (KAN-45) para aceptar A19 | Santiago Avalo | 6-dic | SPI 0,93 → 1,00 |
| CA-8 | Registro diario de horas por persona (KAN-60) para conocer el AC real cada día | Jorman Botero | diario hasta el 9-dic | Hace real el CPI |
| CA-9 | PR pequeños cada día, revisados en menos de 24 h por alguien distinto del autor | Todos | 6–9 dic | EV sin represamiento |
| CA-10 | Congelar el alcance: nada que no esté entre A04 y A21 entra en el sprint | Daniel Gómez | 6–9 dic | Evita más sobrecosto |
| CA-11 | Plan B de la demo: el LLM puede apagarse (`LLM_DESHABILITADO=1`) y la API puede correr por túnel SSH, para que A21 no dependa de la cuota ni del HTTPS | Daniel Gómez / Santiago Avalo | 9-dic | Protege A15 y A21 |

### 9.7 Curva S con la línea base v1 y v2
![Curva S v1 y v2](evm/curva_S_Bananin_v2.png)

**Interpretación:**
- **PV:** la línea gris punteada es la v1, que ya no es alcanzable. La azul es la v2 desde el 5-dic; sube rápido entre el 6 y el 9-dic porque ahí se concentra la integración, y termina en 249 h.
- **EV:** estuvo plano casi todo noviembre, saltó el 4-dic con los PR #16 a #20 y queda junto al PV v2 el 5-dic. Los puntos huecos son lo que depende de aprobaciones y del trabajo del sprint.
- **AC:** la línea roja va por encima del EV desde la primera semana. Esa distancia es el sobrecosto acumulado, y no se cierra con la replanificación.

### 9.8 Datos de esta sección
- `evm/evm_v2.py` calcula todo lo de esta sección y genera `evm/resultados_v2.json` y la curva.
- `evm/datos/linea_base_v2.csv` tiene la línea base v2 por actividad.
- Para el corte real del 9-dic hacen falta: las horas del 3 al 9-dic por persona (KAN-60) y la fecha de fusión de cada PR que acepte una actividad.

---

## 10. Cortes S6 cierre (6-dic) y S7 parcial (9-dic) con la línea base v2

Línea base v2 (CR-02, §9): BAC = **249 h**. Regla 0/100: una actividad suma sus horas al EV el día en que se mezcla en `main` el PR con su evidencia de aceptación. Semáforo y fórmulas: los de §4. Todo sale de `evm/evm_corte_9dic.py` (`evm/resultados_9dic.json`).

### 10.1 Actividades aceptadas desde el 5-dic

| ID | Actividad | Horas | Aceptada | Evidencia (criterio del cronograma v2) |
|---|---|---:|---|---|
| A07 | Captura de 54 bananos y consolidación del dataset (CR-01) | 26 | 6-dic | PR #25 aprueba el CR-02, que reconoce el dataset de 54 bananos con doble etiquetado |
| A19 | Despliegue en AWS del receptor y TimescaleDB | 10 | 6-dic | PR #22 y #24: `PI2/informe_nube.md` (compose sin secretos, 10 variables cada 10 s, base cerrada, rol de solo lectura) |
| A15 | Chat con datos almacenados (LLM) | 20 | 7-dic | PR #27: `POST /api/chat`; RF29 con 10 de 10 preguntas sin inventar datos (`INTERFAZ/Backend/evidencias/resultados/resumen.md`) |
| A12 | Clasificador exportado, paridad en vivo y opciones de venta | 10 | 9-dic | PR #28 (modelo en el backend) y PR #29: paridad con bananos reales, los 3 a ±1 etapa en su primera medición (`paridad.csv`, KAN-51) |
| A20 | Backend `bananin-api` y botón «Medir banano» | 16 | 9-dic | PR #23 y #27 (código); PR #29: capturas de la interfaz con datos reales de la TimescaleDB |
| A21 | Despliegue de la API y prueba de punta a punta | 8 | 9-dic | PR #29: banano real medido de la ESP32 al dashboard y al chat (8-dic). La API corre por túnel SSH (plan B, CA-11); HTTPS en la EC2 queda opcional (KAN-47) |
| A11 | Tabla de contexto, compradores, reglas y decisión con LLM | 20 | 9-dic | PR #27 (RF15–RF18; RNF05 18/18 iguales; RNF07 10/12 escenarios) y validación RF19 del cliente y del bodeguero (`INTERFAZ/Backend/evidencias/validacion/`), en el PR de este corte |
| A05 | Confirmación del bodeguero de la guía de etiquetado | 6 | 9-dic | Mensaje escrito de Fenibal Botero, sin cambios, y `GUIA_ETIQUETADO.md` v1.0, en el PR de este corte |
| | **Total aceptado del 6 al 9-dic** | **116** | | |

Siguen sin aceptar **A04** (prueba de 7 días en la nube, termina el 12-dic), **A16** (pruebas de aceptación), **A17** (README y evidencias) y **A18** (demo del 16-dic): **28 h**.

### 10.2 Horas reales del 3 al 9-dic (AC)

Registradas por cada integrante en KAN-60 (`evm/datos/horas_reales_v2.csv`).

| Persona | 3 | 4 | 5 | 6 | 7 | 8 | 9 | Total |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| Daniel Gómez | 1,5 | 2 | 1 | 2 | 2 | 2,5 | 3 | 14,0 |
| Santiago Avalo | 2 | 1,5 | 1,5 | 0 | 1 | 1 | 1,5 | 8,5 |
| Edward Pinto | 1,5 | 2 | 1 | 0 | 0,5 | 2 | 1,2 | 8,2 |
| Santiago Useche | 0 | 2 | 1 | 2 | 1 | 0 | 1 | 7,0 |
| John Londoño | 0,5 | 1 | 1 | 2 | 1 | 1 | 0 | 6,5 |
| Jorman Botero | 0,5 | 1 | 1 | 0 | 1 | 1 | 0 | 4,5 |
| **Equipo** | 6,0 | 9,5 | 6,5 | 6,0 | 6,5 | 7,5 | 6,7 | **48,7** |

AC acumulado = 189,0 h (hasta el 2-dic, §8.1) + 48,7 h = **237,7 h** al 9-dic. Al 6-dic era 189,0 + 28,0 = **217,0 h**.

### 10.3 Indicadores con fórmulas

**Corte S6 cierre — 6-dic-2026**

| Indicador | Fórmula | Cálculo | Valor | Semáforo |
|---|---|---|---:|:--:|
| BAC | suma de la línea base v2 | — | 249 h | — |
| PV | Σ % planeado × horas | §9.3 | 158,1 h | — |
| EV | Σ horas aceptadas | 105 + 26 (A07) + 10 (A19) | 141,0 h | — |
| AC | horas reales acumuladas | 189,0 + 28,0 (3 al 6-dic) | 217,0 h | — |
| SV | EV − PV | 141,0 − 158,1 | −17,1 h | 🟡 |
| CV | EV − AC | 141,0 − 217,0 | −76,0 h | 🔴 |
| SPI | EV / PV | 141,0 / 158,1 | **0,89** | 🟡 |
| CPI | EV / AC | 141,0 / 217,0 | **0,65** | 🔴 |
| EAC | BAC / CPI | 249 / 0,650 | 383,2 h | — |
| ETC | EAC − AC | 383,2 − 217,0 | 166,2 h | — |
| VAC | BAC − EAC | 249 − 383,2 | −134,2 h | 🔴 |
| TCPI | (BAC − EV) / (BAC − AC) | (249 − 141) / (249 − 217) | 3,38 | 🔴 |

Referencia: EAC₂ = 217,0 + (249 − 141) = 325,0 h.

- **Causa concreta:** el 6-dic solo se habían mezclado el CR-02 (A07) y la evidencia de la nube (A19). A11, A12 y A20 estaban en curso, con fecha planeada del 8 o el 9-dic, pero el PV ya contaba la parte proporcional de sus días. El CPI en rojo es costo hundido de noviembre: 189 h gastadas antes del 2-dic contra 105 h aceptadas al 4-dic.
- **Clasificación:** SPI 0,89 🟡 y CPI 0,65 🔴, los dos < 0,90 → se exige acción.
- **Acciones aplicadas:** CA-8 (registro diario de horas en KAN-60), CA-9 (PR pequeños revisados en < 24 h), CA-10 (alcance congelado en A04–A21) y CA-11 (plan B por túnel SSH para no depender del HTTPS). Ver §9.6.
- **Responsable / fecha:** Daniel Gómez · 6 al 9-dic.

**Corte S7 parcial — 9-dic-2026 (cierre del sprint 3)**

| Indicador | Fórmula | Cálculo | Valor | Semáforo |
|---|---|---|---:|:--:|
| BAC | suma de la línea base v2 | — | 249 h | — |
| PV | Σ % planeado × horas | §9.3 | 225,6 h | — |
| EV | Σ horas aceptadas | 141 + 20 (A15) + 10 (A12) + 16 (A20) + 8 (A21) + 20 (A11) + 6 (A05) | **221,0 h** | — |
| AC | horas reales acumuladas | 189,0 + 48,7 (3 al 9-dic) | **237,7 h** | — |
| SV | EV − PV | 221,0 − 225,6 | −4,6 h | 🟢 |
| CV | EV − AC | 221,0 − 237,7 | −16,7 h | 🟡 |
| SPI | EV / PV | 221,0 / 225,6 | **0,98** | 🟢 |
| CPI | EV / AC | 221,0 / 237,7 | **0,93** | 🟡 |
| EAC | BAC / CPI | 249 / 0,930 | 267,8 h | — |
| ETC | EAC − AC | 267,8 − 237,7 | 30,1 h | — |
| VAC | BAC − EAC | 249 − 267,8 | −18,8 h | 🟡 |
| TCPI | (BAC − EV) / (BAC − AC) | (249 − 221) / (249 − 237,7) | 2,48 | 🔴 |

Referencias: EAC₂ = 237,7 + (249 − 221) = 265,7 h · TCPI frente al EAC = (249 − 221) / (267,8 − 237,7) = 0,93.

- **Causa concreta:** el sprint se completó. El 7-dic entró el chat (PR #27). El 9-dic se mezcló el PR #29, con la prueba real de punta a punta del 8-dic y la paridad del sensor: acepta A12, A20 y A21. Ese mismo día llegaron las validaciones escritas del cliente y del bodeguero, que aceptan A11 y A05. El SV de −4,6 h es A04: la prueba de 7 días sigue corriendo hasta el 12-dic y ya acumula PV. El CV de −16,7 h es el sobrecosto heredado de noviembre: en el sprint se gastaron 26,7 h para 116 h de valor, pero ese valor se había producido en parte en semanas anteriores (lección 12).
- **Clasificación:** SPI 0,98 🟢 · CPI 0,93 🟡. Ninguno es < 0,90, pero el **TCPI de 2,48 🔴** indica que el BAC de 249 h ya no se puede cumplir.
- **Acciones correctivas (por el TCPI en rojo y para proteger el cierre):**

| # | Acción | Responsable | Cuándo | Indicador |
|---|---|---|---|---|
| CA-12 | Adoptar el **EAC de ≈ 268 h** como pronóstico oficial e informarlo al docente en la sustentación, en lugar de prometer el BAC | Daniel Gómez | 9-dic | VAC, EAC |
| CA-13 | Tope de **30 h** de equipo para A04, A16, A17 y A18 (= ETC), con registro diario en KAN-60. Si el 13-dic se llevan más de 20 h, se recorta A17 a lo mínimo del README | Daniel Gómez / Jorman Botero | 10 al 16-dic | CPI, TCPI frente al EAC |
| CA-14 | Repetir la medición de 3 bananos con el procedimiento de 3 zonas (20 s por zona) como **prueba de aceptación** de A16 y ensayo de la demo, reutilizando `evidencias/paridad.py` | Santiago Avalo / Daniel Gómez | 10 al 12-dic | EV de A16 |
| CA-15 | No entra trabajo fuera de A04–A18: el despliegue con HTTPS en la EC2 (KAN-47) y el modelo de banano podrido (PR #26) quedan como opcionales, salvo que entren con un CR | Daniel Gómez | 10 al 16-dic | Evita más sobrecosto |

### 10.4 Curva S actualizada

![Curva S al 9-dic con línea base v1 y v2](evm/curva_S_Bananin_9dic.png)

| Fecha | PV v2 acum. (h) | EV acum. (h) | AC acum. (h) |
|---|---:|---:|---:|
| 4-dic (v1) | 160,3 | 105,0 | 204,5 |
| 5-dic | 141,0 | 105,0 | 211,0 |
| 6-dic | 158,1 | 141,0 | 217,0 |
| 7-dic | 175,3 | 161,0 | 223,5 |
| 8-dic | 206,4 | 161,0 | 231,0 |
| **9-dic** | **225,6** | **221,0** | **237,7** |
| 16-dic (plan) | 249,0 | — | — |

El corte S6c (§9.4) usó un EV de 131 h al 5-dic, suponiendo que el CR-02 se aprobaba ese día. El PR #25 se mezcló el 6-dic, así que en esta serie real el valor de A07 aparece el 6-dic. El AC del 4 y el 5-dic ya incluye las horas registradas después en KAN-60.

**Interpretación de las tres líneas:**
- **PV (azul):** con la v2 sube rápido del 6 al 9-dic, porque ahí se concentró la integración (backend, LLM, chat y prueba de punta a punta). Del 10 al 16-dic casi se aplana: solo quedan 28 h de pruebas, documentación y demo.
- **EV (verde):** sube en escalones el 6, el 7 y el 9-dic, cada uno cuando se mezcló el PR con la evidencia. El 9-dic **queda casi encima del PV** (SV −4,6 h): por primera vez el proyecto va al día con su plan.
- **AC (rojo):** sigue por encima de las otras dos, pero su pendiente bajó: de 33–43 h por semana en noviembre a unas 6–7 h por día en el sprint. **La distancia entre AC y EV se redujo de 84 h (4-dic) a 16,7 h (9-dic).** Esa distancia es el sobrecosto que ya no se recupera y que explica que el EAC (≈ 268 h) quede por encima del BAC (249 h).
- **Hacia el 16-dic:** si el equipo gasta las ≈ 30 h del ETC para ganar las 28 h restantes, las tres líneas terminan cerca: EV = 249 h, AC ≈ 268 h.

### 10.5 Datos de esta sección
- `evm/datos/aceptaciones_v2.csv`: fecha y evidencia de cada aceptación desde el 5-dic.
- `evm/datos/horas_reales_v2.csv`: horas por persona y por día del 3 al 9-dic (KAN-60).
- `python GESTION/Seguimiento/evm/evm_corte_9dic.py GESTION/Seguimiento/evm` recalcula los dos cortes, verifica las identidades (SV, CV y EAC × CPI = BAC) y regenera `curva_S_Bananin_9dic.png` y `resultados_9dic.json`.
