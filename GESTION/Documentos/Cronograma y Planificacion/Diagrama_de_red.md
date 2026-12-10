# Diagrama de red y ruta crítica del proyecto Bananín

**Línea base v2 (CR-02, 5-dic-2026).** Duraciones, fechas y responsables salen de `Cronograma.md` v2.0. El equipo definió las dependencias a partir de qué necesita cada actividad para empezar.

**Resultado:** la ruta crítica es **A01 → A02 → A03 → A19 → A20 → A15 → A21 → A16 → A17 → A18**, con A11 y A12 también sin holgura. Va del nodo sensor y su firmware a la nube, el backend, el chat, la integración, las pruebas y la demo. Cualquier día de retraso en ella movía la entrega.

## Diagrama de red

Las cajas rojas y las flechas gruesas son la ruta crítica. «CC +n d» es una dependencia comienzo-comienzo (la siguiente empieza n días después de que empieza la anterior); las demás son fin-comienzo.

```mermaid
flowchart LR
  A01["A01 · Alcance y decisión MQ-135<br/>2 d · holgura 0"]
  A02["A02 · Hardware, calibración y firmware<br/>4 d · holgura 0"]
  A06["A06 · Adquirir bananos<br/>5 d · holgura 20"]
  A03["A03 · Envío MQTT/TLS<br/>38 d · holgura 0"]
  A08["A08 · Acuerdo entre etiquetadores (kappa)<br/>19 d · holgura 7"]
  A07["A07 · Captura de 54 bananos (CR-01)<br/>16 d · holgura 1"]
  A09["A09 · Limpieza y variables<br/>16 d · holgura 1"]
  A10["A10 · Entrenar y comparar modelos<br/>12 d · holgura 1"]
  A13["A13 · Interfaz Inicio<br/>2 d · holgura 1"]
  A14["A14 · Interfaz Historial<br/>2 d · holgura 1"]
  A19["A19 · Nube AWS: receptor y TimescaleDB<br/>2 d · holgura 0"]
  A04["A04 · Prueba de 7 días<br/>7 d · holgura 3"]
  A05["A05 · Validación de la guía (bodeguero)<br/>4 d · holgura 6"]
  A11["A11 · Tabla, reglas y decisión LLM<br/>3 d · holgura 0"]
  A12["A12 · Clasificador exportado y paridad<br/>4 d · holgura 0"]
  A20["A20 · Backend y botón Medir<br/>3 d · holgura 0"]
  A15["A15 · Chat con LLM<br/>2 d · holgura 0"]
  A21["A21 · Prueba de punta a punta<br/>2 d · holgura 0"]
  A16["A16 · Pruebas de aceptación<br/>3 d · holgura 0"]
  A17["A17 · README y guion de la demo<br/>6 d · holgura 0"]
  A18["A18 · Demo y entrega (H5)<br/>1 d · holgura 0"]
  A01 ==>|CC +0 d| A02
  A01 -->|CC +0 d| A06
  A02 ==>|CC +2 d| A03
  A02 --> A07
  A06 --> A07
  A06 --> A08
  A07 -->|CC +0 d| A09
  A09 -->|CC +4 d| A10
  A01 --> A13
  A01 --> A14
  A03 ==> A19
  A19 --> A04
  A08 --> A05
  A10 --> A11
  A10 --> A12
  A19 ==> A20
  A13 --> A20
  A14 --> A20
  A11 ==> A15
  A20 ==> A15
  A12 ==>|CC +2 d| A21
  A15 ==>|CC +0 d| A21
  A20 ==> A21
  A21 ==> A16
  A16 ==>|CC +0 d| A17
  A17 ==> A18
  A04 --> A18
  A05 --> A18
  classDef critica fill:#ffe0dc,stroke:#c0392b,stroke-width:3px,color:#1b2430
  class A01,A02,A03,A11,A12,A15,A16,A17,A18,A19,A20,A21 critica
```

## Cálculo de fechas tempranas, tardías y holgura

Método de la ruta crítica sobre el calendario de la línea base v2. El paso hacia adelante usa las fechas planeadas (inicio temprano = inicio planeado). El paso hacia atrás parte de la fecha límite, la demo del 16-dic: inicio tardío = fin tardío − duración + 1. Holgura total = inicio tardío − inicio temprano, en días.

| ID | Actividad | Predecesoras | Duración (d) | Inicio temprano | Fin temprano | Inicio tardío | Fin tardío | Holgura (d) | Crítica |
|---|---|---|---:|---|---|---|---|---:|:--:|
| **A01** | Alcance y decisión MQ-135 | — | 2 | 26-oct | 27-oct | 26-oct | 27-oct | 0 | Sí |
| **A02** | Hardware, calibración y firmware | A01 (CC+0) | 4 | 26-oct | 29-oct | 26-oct | 29-oct | 0 | Sí |
| A06 | Adquirir bananos | A01 (CC+0) | 5 | 26-oct | 30-oct | 15-nov | 19-nov | 20 | No |
| **A03** | Envío MQTT/TLS | A02 (CC+2) | 38 | 28-oct | 4-dic | 28-oct | 4-dic | 0 | Sí |
| A08 | Acuerdo entre etiquetadores (kappa) | A06 | 19 | 16-nov | 4-dic | 23-nov | 11-dic | 7 | No |
| A07 | Captura de 54 bananos (CR-01) | A02, A06 | 16 | 19-nov | 4-dic | 20-nov | 5-dic | 1 | No |
| A09 | Limpieza y variables | A07 (CC+0) | 16 | 19-nov | 4-dic | 20-nov | 5-dic | 1 | No |
| A10 | Entrenar y comparar modelos | A09 (CC+4) | 12 | 23-nov | 4-dic | 24-nov | 5-dic | 1 | No |
| A13 | Interfaz Inicio | A01 | 2 | 3-dic | 4-dic | 4-dic | 5-dic | 1 | No |
| A14 | Interfaz Historial | A01 | 2 | 3-dic | 4-dic | 4-dic | 5-dic | 1 | No |
| **A19** | Nube AWS: receptor y TimescaleDB | A03 | 2 | 4-dic | 5-dic | 4-dic | 5-dic | 0 | Sí |
| A04 | Prueba de 7 días | A19 | 7 | 6-dic | 12-dic | 9-dic | 15-dic | 3 | No |
| A05 | Validación de la guía (bodeguero) | A08 | 4 | 6-dic | 9-dic | 12-dic | 15-dic | 6 | No |
| **A11** | Tabla, reglas y decisión LLM | A10 | 3 | 6-dic | 8-dic | 6-dic | 8-dic | 0 | Sí |
| **A12** | Clasificador exportado y paridad | A10 | 4 | 6-dic | 9-dic | 6-dic | 9-dic | 0 | Sí |
| **A20** | Backend y botón Medir | A19, A13, A14 | 3 | 6-dic | 8-dic | 6-dic | 8-dic | 0 | Sí |
| **A15** | Chat con LLM | A11, A20 | 2 | 8-dic | 9-dic | 8-dic | 9-dic | 0 | Sí |
| **A21** | Prueba de punta a punta | A12 (CC+2), A15 (CC+0), A20 | 2 | 8-dic | 9-dic | 8-dic | 9-dic | 0 | Sí |
| **A16** | Pruebas de aceptación | A21 | 3 | 10-dic | 12-dic | 10-dic | 12-dic | 0 | Sí |
| **A17** | README y guion de la demo | A16 (CC+0) | 6 | 10-dic | 15-dic | 10-dic | 15-dic | 0 | Sí |
| **A18** | Demo y entrega (H5) | A17, A04, A05 | 1 | 16-dic | 16-dic | 16-dic | 16-dic | 0 | Sí |

Por qué las dependencias comienzo-comienzo: la limpieza (A09) y el modelado (A10) se hicieron mientras llegaban los datos de la captura (A07); el chat (A15) y la prueba de punta a punta (A21) arrancaron con el backend a medio hacer.

## Lectura para la gestión

- **El retraso de noviembre cayó sobre la ruta crítica.** El nodo sensor (A02, hito H2) se terminó el 18-nov en vez del 21-oct. Como A02 → A03 → A19 no tenían holgura, todo lo que dependía de la nube se corrió al último sprint. Por eso fue necesaria la replanificación CR-02.
- **Las actividades con holgura** fueron la compra de los bananos (A06, 20 días), la concordancia entre etiquetadores (A08, 7 días), la validación del bodeguero (A05, 6 días) y la prueba de 7 días (A04, 3 días). Ahí estaba el margen para mover gente hacia la ruta crítica.
- **El docente adelantó la sustentación del 16 al 10-dic.** A16, A17 y A18 eran críticas y sin holgura, así que no hubo margen que absorber: se comprimieron (*fast tracking*) y se ejecutan el mismo 10-dic. La prueba de 7 días (A04) no alcanza a completarse antes de la sustentación.
- Para recalcular: el script del equipo y las fechas de `Cronograma.md`; las dependencias son las de la columna «Predecesoras».
