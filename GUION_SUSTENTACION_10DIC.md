# Guion de la sustentación de Bananín (jueves 10-dic-2026)

Una sola charla con el profesor. Primero **gestión** (Jorman y John, unos 10 min), después **producto y demo** (Daniel, Avalo, Edward y Useche, unos 20 min). Daniel abre, hace los puentes y cierra.

**Repo:** https://github.com/daniel-gomez-cano/2026-2-profe-alvaro-wozniak · **Jira:** https://daniel-bananin.atlassian.net (proyecto KAN)

**Regla de oro:** hoy no se cambia código. Si algo falla, se usa el plan B (§5) y se sigue hablando.

---

## 1. Antes de entrar (de ahora a 10 minutos antes)

| Quién | Qué deja listo |
|---|---|
| **Daniel** (su portátil) | `git pull` en `main`. Revisar que `INTERFAZ/Backend/.env` exista (no está en GitHub, a propósito). Abrir el túnel SSH, levantar el backend y luego el frontend (pasos en `INTERFAZ/DEMO.md` §0). Tener abiertas las diapositivas y el banco de preguntas. |
| **Avalo y Edward** | Encender la ESP32 **5 minutos antes** y comprobar que el dashboard diga «Sensor en línea». Tener a mano un banano verde y uno maduro. |
| **Useche** | Probar en el dashboard: Inicio → Datos → Historial → Chat. Mirar la campana de alertas. |
| **Jorman** | Pestañas abiertas: tablero de Jira (sprints), KAN-60 (horas), `Cronograma.md` y `Diagrama_de_red.md` en GitHub. |
| **John** | Pestañas abiertas: `Seguimiento_EVM_Bananin.md`, `Plan_de_sprints.md` y el canal de Slack del equipo. |
| **Todos** | Repasar sus preguntas del banco de preguntas. **Decidir antes de empezar** si la demo va con el sensor real o con el plan B. |

---

## 2. Apertura (Daniel, 1 min)

> «Bananín es un nodo IoT que mide el color y los gases de un banano y le dice al comercializador a dónde mandarlo según cuánta vida útil le queda: exportación, venta nacional, venta inmediata o transformación. Primero les mostramos cómo gestionamos el proyecto y después el producto funcionando.»

Presentar al equipo en una frase: Daniel, gerente; Jorman y John, gestión; Avalo y Edward, hardware y nube; Useche, interfaz.

---

## 3. Parte de gestión (Jorman y John, unos 10 min)

### 3.1 Jorman: cómo organizamos el trabajo (5 min)

1. **Cronograma** (`GESTION/Documentos/Cronograma y Planificacion/Cronograma.md`)
   - 21 actividades (A01 a A21) en 7 fases y 5 hitos (H1 a H5).
   - Hubo **dos cambios de alcance formales**:
     - **CR-01** reconoce el dataset de 54 bananos;
     - **CR-02** (5-dic) agrega nube, backend y despliegue de la API y reprograma lo que faltaba.
   - El presupuesto pasó de **215 h a 249 h**.
   - Frase clave: «No escondimos el atraso: lo formalizamos con una línea base nueva, y los cortes viejos no se recalcularon.»
2. **Ruta crítica** (`GESTION/Documentos/Cronograma y Planificacion/Diagrama_de_red.md`)
   - Mostrar el diagrama: las cajas rojas son la ruta crítica, del sensor a la nube, el backend, el chat, la integración y la demo.
   - El nodo sensor (H2) se terminó el 18-nov en vez del 21-oct. Como estaba en la ruta crítica, empujó todo al último sprint.
   - Las actividades con holgura (compra de bananos, concordancia de etiquetas) son las que nos dieron margen.
3. **Jira** (https://daniel-bananin.atlassian.net)
   - 3 sprints: 5, 14 y 24 tareas terminadas.
   - Abrir una tarea cualquiera para mostrar su criterio de aceptación, su etiqueta `evm-Axx` y los comentarios con el enlace al PR.
   - Abrir **KAN-60** para mostrar las horas registradas por persona y por día.

### 3.2 John: cómo medimos el avance (5 min)

1. **EVM** (`GESTION/Seguimiento/Seguimiento_EVM_Bananin.md`, la tabla de arriba)
   - Cifras al 9-dic: **EV 221 h, AC 237,7 h, PV 225,6 h**.
   - **SPI 0,98 🟢**: el cronograma quedó casi al día.
   - **CPI 0,93 🟡**: gastamos un poco más de lo planeado.
   - **EAC ≈ 268 h**, unas 19 h por encima del BAC.
   - Regla 0/100: una actividad solo suma valor cuando está terminada **y aceptada** con un PR en `main`.
   - Frase clave: «Noviembre nos costó caro (CPI 0,56). En los sprints lo subimos a 0,93, pero ese sobrecosto ya no se recupera, y lo decimos.»
   - Si pregunta cómo se calculó: con los scripts de `GESTION/Seguimiento/evm/`; cualquiera puede volver a correrlos.
2. **Plan de sprints** (`GESTION/Seguimiento/Plan_de_sprints.md`): lo planeado frente a lo ejecutado, y qué ajustamos después de cada sprint.
3. **Slack:** mostrar el canal del equipo con un par de ejemplos de coordinación (un aviso de PR, un reparto de tareas, una decisión).

**Puente** (Daniel): «Eso es cómo lo gestionamos; ahora, qué construimos.»

---

## 4. Parte de producto y demo (unos 20 min)

Sigue el orden de las diapositivas.

| Diapositivas | Quién | Idea central |
|---|---|---|
| Contexto y cifras | **Edward** | Cuánto banano se pierde por no saber su maduración a tiempo. |
| Usuarios y por qué IoT | **Daniel** | Comercializador, bodeguero y cliente. Medir sin abrir ni dañar la fruta, en el momento. |
| Arquitectura | **Avalo** | ESP32-S3 → MQTT/TLS → EMQX → TimescaleDB en AWS → API FastAPI → dashboard React. |
| Flujo de datos | **Useche** | De una lectura a una decisión con explicación. |
| Decisiones e innovación | **Edward** | Random Forest + tabla de contexto validada por la cliente + reglas + LLM que explica. |
| Capa de dispositivo | **Edward y Avalo** | TCS34725 (color) y MQ-135 (gases); la lectura aparece en el dashboard en segundos. |
| **Demo en vivo** | **Useche** guía; **Daniel**, chat | Ver abajo. |
| Equipo y cierre | **Daniel** | Ver §6. |

**Demo** (guion detallado en `INTERFAZ/DEMO.md`):
1. **Avalo:** pone el banano verde en el sensor.
2. **Useche:** muestra la franja «Sensor en línea», la etapa, los días de vida útil, el destino recomendado y la confianza.
3. **Useche:** abre la campana de alertas.
4. **Avalo:** cambia al banano maduro. **Useche:** muestra cómo cambian la etapa y el destino.
5. **Daniel:** hace una pregunta en el chat, por ejemplo «¿por qué no lo mando a exportación?».
6. **Useche:** muestra el Historial.

---

## 5. Plan B (se decide antes de empezar, no en medio)

| Si falla… | Qué hacer | Qué decir |
|---|---|---|
| El sensor o la red | Poner `FUENTE_DATOS=simulada` en el `.env` y reiniciar el backend. | «Son lecturas reales que capturamos con este mismo sensor.» |
| Todo el sistema | Mostrar las capturas de `INTERFAZ/Backend/evidencias/capturas/` y el informe de la prueba de punta a punta. | «Así funcionó en la prueba del 8-dic.» |
| El chat (cuota de Gemini) | Mostrar la recomendación que ya está guardada. | «El LLM tiene límite de llamadas; la decisión no depende de él.» |

---

## 6. Cierre (Daniel, 1 min)

> «Hicimos el ciclo completo: un sensor real, en la nube, con un modelo validado y una recomendación que el cliente aprobó por escrito. Gestionado con línea base, cambios formales y EVM medido con horas reales.»

---

## 7. Lo que se dice con honestidad si preguntan

- **¿Hicieron la prueba continua de 7 días (A04, KAN-46)?** No se completó. El nodo no estuvo encendido toda la semana y no hay evidencia, así que no cuenta como valor ganado.
- **¿Tienen actuadores o pantalla?** No. Por alcance y presupuesto el nodo solo mide; las alertas están en el dashboard.
- **¿El MQ-135 separa las etapas?** No lo suficiente por sí solo. Por eso el color pesa más y no hay alerta por gas.
- **¿Por qué se pasaron del presupuesto?** El atraso del nodo sensor en noviembre cayó en la ruta crítica. Lo formalizamos con CR-02 y lo reportamos en el EVM.
- **Validaciones:** Isabella (cliente) aprobó la tabla de destinos y Fenibal (bodeguero) la escala de etapas, ambos el 9-dic. Están en `INTERFAZ/Backend/evidencias/validacion/`.

---

## 8. Archivos importantes en GitHub (rama `main`)

**Gestión (GPS)**

| Documento | Ruta |
|---|---|
| Acta de constitución | `GESTION/Documentos/Acta de constitución del proyecto.md` |
| Requisitos | `GESTION/Documentos/Requisitos.md` |
| EDT, criterios y RACI | `GESTION/Documentos/EDT_Bananin_criterios_RACI.md` |
| OBS (organigrama) | `GESTION/Documentos/OBS_Bananin.md` |
| **Cronograma v2** | `GESTION/Documentos/Cronograma y Planificacion/Cronograma.md` |
| **Diagrama de red y ruta crítica** | `GESTION/Documentos/Cronograma y Planificacion/Diagrama_de_red.md` |
| Presupuesto | `GESTION/Documentos/Cronograma y Planificacion/Presupuesto.md` |
| Criterios de planificación | `GESTION/Documentos/Cronograma y Planificacion/Criterios de Planificacion.md` |
| Riesgos | `GESTION/Documentos/Riesgos_proyecto_Bananin.md` |
| Plan de calidad | `GESTION/Documentos/Calidad.md` |
| **Seguimiento EVM** | `GESTION/Seguimiento/Seguimiento_EVM_Bananin.md` |
| Scripts y resultados del EVM | `GESTION/Seguimiento/evm/` |
| **Plan de sprints** | `GESTION/Seguimiento/Plan_de_sprints.md` |

**Producto (PI2)**

| Qué | Ruta |
|---|---|
| Firmware del nodo (ESP32-S3) | `PI2/Banano-iot/src/main.cpp` |
| Notebook del modelo | `PI2/Banano-iot/Modelado/Bananin.ipynb` |
| Informe de la nube (AWS, EMQX, TimescaleDB) | `PI2/informe_nube.md` |
| Guías de dataset y etiquetado | `Archivos Varios/GUIA_DATASET.md` y `Archivos Varios/GUIA_ETIQUETADO.md` |
| Cómo correr todo | `INTERFAZ/README.md` |
| **Guion de la demo y plan B** | `INTERFAZ/DEMO.md` |
| Backend (API, decisión, alertas, LLM) | `INTERFAZ/Backend/app/` y `INTERFAZ/Backend/README.md` |
| Tabla de destinos validada | `INTERFAZ/Backend/datos/tabla_contexto.json` |
| Pruebas automáticas | `INTERFAZ/Backend/tests/test_logica.py` |
| Resultados de las pruebas del LLM | `INTERFAZ/Backend/evidencias/resultados/resumen.md` |
| **Validación de la cliente y del bodeguero** | `INTERFAZ/Backend/evidencias/validacion/` |
| **Capturas de la demo (plan B)** | `INTERFAZ/Backend/evidencias/capturas/` |
| Frontend (dashboard) | `INTERFAZ/Frontend/src/` |

**Fuera de GitHub, a propósito:** el `.env` y las claves (están en el portátil de Daniel y en el servidor), las diapositivas y el banco de preguntas (enlaces de Claude que Daniel comparte con el equipo).
