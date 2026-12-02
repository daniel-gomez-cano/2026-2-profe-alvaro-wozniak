# Gestión del riesgo del proyecto Bananin

*Versión del 1 de diciembre de 2026. Equipo: Daniel Gómez Cano (gerente), Santiago Avalo Monsalve, Edward Pinto, Santiago Useche, John Londoño y Jorman Botero. Se construyó con la EDT delante (`EDT_Bananin_criterios_RACI.md`) y con los supuestos del Acta (§7), que aquí se citan como **S1–S8** en el orden en que aparecen.*

## 1. Escalas y reglas

| Nivel | Probabilidad (de que ocurra) | Impacto si ocurre (en horas-persona) |
|:-:|---|---|
| 1 | Muy baja (10 %) | ≤ 2 h |
| 2 | Baja (30 %) | 3 a 8 h |
| 3 | Media (50 %) | 9 a 16 h |
| 4 | Alta (70 %) | 17 a 32 h |
| 5 | Muy alta (90 %) | más de 32 h |

**Severidad = probabilidad × impacto** (1 a 25). Zona **roja** ≥ 15 (plan de respuesta escrito, con responsable y fecha), **ámbar** 8 a 14 (vigilancia activa y disparador definido), **verde** ≤ 7 (se registra y se revisa de vez en cuando). El **costo esperado** es probabilidad (en %) × impacto (en horas).

## 2. Identificación (dos pasadas)

**Primera pasada: la EDT, paquete por paquete.** Para cada paquete se preguntó qué podría impedir que se termine bien.

| Paquete de la EDT | Riesgos identificados |
|---|---|
| 0 Bananin (integración y demo) | R-08, R-17 |
| 1.1 Lista de datos | Sin riesgo propio: depende de los datos que llegan (R-04) |
| 1.2 Descargar informe | R-06 |
| 1.3 Filtrar datos | Sin riesgo propio significativo |
| 1.4 Interfaz (historial) | R-12, R-14 |
| 2.1.1 Sensor | R-02, R-03, R-04, R-09 |
| 2.1.2 Modelo determinista | R-01, R-09, R-10, R-15 |
| 2.1.3 Interfaz con los valores | R-14 |
| 2.2.1 Modelo no determinista | R-05, R-11, R-13 |
| 2.2.2 Interfaz con texto | R-12 |
| 3.1 Interfaz (ChatBot) | R-12, R-14 |
| 3.2 LLM (ChatBot) | R-07, R-13 |
| Gestión del proyecto (transversal) | R-08, R-16, R-17, R-18, R-19 |

**Segunda pasada: los supuestos del Acta convertidos en riesgos.**

| Supuesto (Acta §7) | Riesgo |
|---|---|
| S1. El docente acepta un dataset propio | R-16 |
| S2. Un solo TCS34725 basta | R-03 |
| S3. Un solo MQ-135 aporta información | R-02 |
| S4. Los 25 bananos cubren las etapas | R-01, R-15 |
| S5. La escala de 4 etapas la entienden dos etiquetadores sin experiencia | R-10 |
| S6. La tabla de contexto es suficientemente realista | R-11 |
| S7. Hay WiFi estable, ESP32-S3 y acceso a la API del LLM | R-04, R-13, R-14 |
| S8. Docente y cliente responden en máximo 7 días hábiles | R-16 |

## 3. Registro de riesgos

Cada riesgo está enunciado con la estructura **debido a… / podría ocurrir… / lo que provocaría…**.

| ID | Enunciado | Categoría | Origen | P | I | Impacto (h) | Severidad | Zona |
|---|---|---|---|:-:|:-:|:-:|:-:|:-:|
| R-01 | **Debido a** que el dataset es propio y de solo 25 bananos, **podría ocurrir** que el clasificador sobreajuste (memorice los bananos de entrenamiento), **lo que provocaría** que no se alcance el 85 % de coincidencia ±1 etapa en bananos no vistos. | Técnico | EDT 2.1.2 · S4 | 4 | 5 | 40 | 20 | 🔴 Roja |
| R-02 | **Debido a** que el MQ-135 es poco selectivo, deriva con el tiempo y depende de la temperatura y la humedad, **podría ocurrir** que sus lecturas no sean comparables entre sesiones, **lo que provocaría** que no aporte información al clasificador y la comparación solo color vs. color + MQ-135 salga sin diferencia. | Técnico | EDT 2.1.1 · S3 | 4 | 3 | 12 | 12 | 🟠 Ámbar |
| R-03 | **Debido a** que el TCS34725 lee un área pequeña y la cáscara no tiene color uniforme, **podría ocurrir** que las lecturas RGB sean ruidosas o sesgadas, **lo que provocaría** que las etiquetas y el modelo resulten inconsistentes. | Técnico | EDT 2.1.1 · S2 | 3 | 3 | 10 | 9 | 🟠 Ámbar |
| R-04 | **Debido a** que el nodo depende del WiFi y su buffer local es limitado (500 tomas), **podría ocurrir** que se pierdan o se dupliquen tomas, **lo que provocaría** que se reciba menos del 95 % de las lecturas programadas y queden huecos en el dataset. | Técnico | EDT 2.1.1 · S7 | 3 | 3 | 9 | 9 | 🟠 Ámbar |
| R-05 | **Debido a** que el LLM no es determinista y el equipo tiene poca experiencia con LLM, **podría ocurrir** que la misma entrada produzca acciones distintas o decisiones absurdas, **lo que provocaría** que no se cumpla la consistencia del 90 % y el cliente pierda la confianza en la recomendación. | Técnico | EDT 2.2.1 | 3 | 4 | 20 | 12 | 🟠 Ámbar |
| R-06 | **Debido a** que la descarga del informe depende de una conexión que puede ser intermitente, **podría ocurrir** que el archivo PDF/CSV se corrompa, **lo que provocaría** que el usuario no pueda ver el informe. | Técnico | EDT 1.2 | 2 | 2 | 4 | 4 | 🟢 Verde |
| R-07 | **Debido a** que las preguntas de prueba del chatbot las redacta un equipo sin experiencia previa con LLM, **podría ocurrir** que el chatbot responda mal o invente valores que no están en el sistema, **lo que provocaría** que se muestren respuestas incorrectas durante la demo. | Técnico | EDT 3.2 | 3 | 2 | 5 | 6 | 🟢 Verde |
| R-08 | **Debido a** que la disponibilidad real del equipo es menor que la prevista (8 h/semana por persona, con prácticas profesionales, tesis y otras materias, e integrantes que solo cursan una de las dos materias), **podría ocurrir** que algunos paquetes de trabajo no se terminen a tiempo, **lo que provocaría** que la demo del 16 de diciembre quede incompleta. | Personas | Gestión · EDT 0 | 5 | 4 | 30 | 20 | 🔴 Roja |
| R-09 | **Debido a** que el conocimiento de firmware, calibración y entrenamiento está concentrado en pocos integrantes, **podría ocurrir** que alguno de ellos se ausente sin que otro pueda reemplazarlo, **lo que provocaría** que nadie pueda reproducir el nodo ni el entrenamiento a tiempo. | Personas | EDT 2.1.1, 2.1.2 | 2 | 4 | 20 | 8 | 🟠 Ámbar |
| R-10 | **Debido a** que los dos etiquetadores no tienen experiencia previa y la escala E1–E4 es visual, **podría ocurrir** que sus etiquetas difieran, **lo que provocaría** que el acuerdo baje de 90 % (±1 etapa) y las etiquetas no sirvan para entrenar. | Personas | EDT 2.1.2 · S5 | 3 | 4 | 18 | 12 | 🟠 Ámbar |
| R-11 | **Debido a** que la tabla de contexto (destinos, tiempos de transporte, precios de referencia) se definió con literatura y sin validación del cliente, **podría ocurrir** que la tabla no sea realista, **lo que provocaría** que las recomendaciones no le sirvan al cliente para decidir. | Requisitos | EDT 2.2.1 · S6 | 3 | 4 | 17 | 12 | 🟠 Ámbar |
| R-12 | **Debido a** que el cliente solo vería el dashboard al final del proyecto, **podría ocurrir** que la pantalla no le sirva para decidir el destino de un lote, **lo que provocaría** que haya que rehacer la interfaz después de la demo. | Requisitos | EDT 2.2.2, 3.1 | 2 | 4 | 20 | 8 | 🟠 Ámbar |
| R-13 | **Debido a** que el LLM (Google Gemini API) se usa por la capa gratuita de un proveedor externo, **podría ocurrir** que se agote la cuota o cambie el servicio durante las pruebas o la demo, **lo que provocaría** que el sistema no pueda generar recomendaciones ni responder en el chat. | Externo | EDT 2.2.1, 3.2 · S7 | 3 | 4 | 18 | 12 | 🟠 Ámbar |
| R-14 | **Debido a** que el dashboard y la base de datos dependen de planes gratuitos de la nube (por ejemplo Firebase), **podría ocurrir** que se agoten los créditos o las cuotas, **lo que provocaría** que el dashboard no esté accesible durante la demo. | Externo | EDT 1.4, 2.1.3, 3.1 · S7 | 2 | 4 | 18 | 8 | 🟠 Ámbar |
| R-15 | **Debido a** que la maduración sigue su ritmo natural y no se acelera sin alterar el experimento, **podría ocurrir** que algunas etapas (E1–E4) queden con pocos bananos, **lo que provocaría** que las clases queden desbalanceadas y las métricas sean poco confiables. | Externo | EDT 2.1.2 · S4 | 3 | 4 | 24 | 12 | 🟠 Ámbar |
| R-16 | **Debido a** que el docente y el cliente tienen otras ocupaciones, **podría ocurrir** que tarden más de 7 días hábiles en responder o validar, **lo que provocaría** que entregables queden bloqueados esperando una aprobación. | Externo | Gestión · S1, S8 | 3 | 3 | 9 | 9 | 🟠 Ámbar |
| R-17 | **Debido a** que dashboard, historial, chatbot e integración se concentran entre el 3 y el 16 de diciembre y no hay integración continua, **podría ocurrir** que los módulos no se conecten a tiempo, **lo que provocaría** que la demo de punta a punta quede incompleta. | Proceso | Gestión · EDT 0 | 4 | 4 | 28 | 16 | 🔴 Roja |
| R-18 | **Debido a** que el archivo de configuración del nodo (src/secrets.h, con WiFi y claves de Firebase) quedó versionado en un repositorio público, **podría ocurrir** que terceros usen esas credenciales, **lo que provocaría** que se alteren o se borren datos del dataset y se generen costos no previstos. | Proceso | Gestión · RNF12 | 4 | 4 | 24 | 16 | 🔴 Roja |
| R-19 | **Debido a** que el equipo no registra las horas reales por paquete de trabajo, **podría ocurrir** que el costo real (AC) del seguimiento EVM sea una estimación y no una medición, **lo que provocaría** que la curva S y el CPI no sean confiables en la sustentación. | Proceso | Gestión · EVM | 3 | 3 | 10 | 9 | 🟠 Ámbar |

Cobertura por categoría: Técnico (7), Personas (3), Requisitos (2), Externo (4), Proceso (3). Los riesgos de **personas** (R-08, R-09, R-10) y de **dependencias externas** (R-13 a R-16) tienen presencia propia, no solo los técnicos.

## 4. Matriz de probabilidad e impacto

| Probabilidad \ Impacto | 1 Muy bajo | 2 Bajo | 3 Medio | 4 Alto | 5 Muy alto |
|---|:-:|:-:|:-:|:-:|:-:|
| **5** (90 %) | 🟢 · | 🟠 · | 🔴 · | 🔴 R-08 | 🔴 · |
| **4** (70 %) | 🟢 · | 🟠 · | 🟠 R-02 | 🔴 R-17, R-18 | 🔴 R-01 |
| **3** (50 %) | 🟢 · | 🟢 R-07 | 🟠 R-03, R-04, R-16, R-19 | 🟠 R-05, R-10, R-11, R-13, R-15 | 🔴 · |
| **2** (30 %) | 🟢 · | 🟢 R-06 | 🟢 · | 🟠 R-09, R-12, R-14 | 🟠 · |
| **1** (10 %) | 🟢 · | 🟢 · | 🟢 · | 🟢 · | 🟢 · |

🔴 roja (≥ 15) · 🟠 ámbar (8 a 14) · 🟢 verde (≤ 7)

## 5. Cuantificación de los riesgos rojos

Para los riesgos de zona roja se compara **no hacer nada** (costo esperado = P × impacto) con **mitigar** (costo esperado = P' × I' + costo de mitigar), todo en horas-persona.

| Riesgo | P | Impacto (h) | Costo esperado sin mitigar | Mitigación | Costo de mitigar (h) | P' | I' (h) | Costo esperado con mitigación | Decisión |
|---|:-:|:-:|:-:|---|:-:|:-:|:-:|:-:|---|
| R-01 | 70 % | 40 | **28 h** | Validación por banano, modelos simples y más tomas por sesión | 8 | 30 % | 40 | **20 h** | Mitigar: ahorra 8 h |
| R-08 | 90 % | 30 | **27 h** | Priorización por peso de la EDT, recorte acordado del ChatBot e historial y reunión semanal | 8 | 70 % | 18 | **20,6 h** | Mitigar: ahorra 6,4 h |
| R-17 | 70 % | 28 | **19,6 h** | Integrar el esqueleto de punta a punta antes del 9 de diciembre | 6 | 30 % | 28 | **14,4 h** | Mitigar: ahorra 5,2 h |
| R-18 | 70 % | 24 | **16,8 h** | Quitar secrets.h del repositorio, rotar claves y buscador de secretos | 3 | 10 % | 24 | **5,4 h** | Mitigar: ahorra 11,4 h |

En los cuatro casos el costo esperado con mitigación (incluido lo que cuesta mitigar) es menor que el de no hacer nada, por eso se decide mitigar. El costo total de estas cuatro respuestas es de **25 h** (11,6 % de las 215 h del plan) y se absorbe dentro de las horas de cada paquete.

## 6. Plan de respuesta

Para los rojos la respuesta completa es obligatoria; para los ámbar se incluye al menos el disparador (aquí también estrategia, acción y responsable). Estrategias posibles: evitar, mitigar, transferir, aceptar o escalar.

| ID | Zona | Estrategia | Acción concreta | Responsable | Disparador | Estado |
|---|:-:|---|---|---|---|---|
| R-01 | 🔴 | Mitigar | Validar siempre por banano (nunca por toma), usar modelos simples con regularización y reportar la coincidencia exacta y la de ±1 etapa en bananos no vistos. | Santiago Avalo | La coincidencia ±1 etapa en validación por banano queda por debajo de 85 %, o la diferencia entre entrenamiento y validación supera 15 puntos. | Abierto |
| R-08 | 🔴 | Mitigar | Priorizar por el peso de la EDT (primero 2.1 y 2.2, que suman 60 %), acordar desde ya que el ChatBot (10 %) y el historial se recortan primero, y hacer una reunión semanal de 30 minutos con el tablero al día. | Daniel Gómez | El SPI semanal baja de 0,90 o un paquete lleva 5 días sin avance. | Abierto |
| R-17 | 🔴 | Mitigar | Integrar el esqueleto de punta a punta (nodo → base de datos → modelo → LLM → dashboard) con datos de prueba antes del 9 de diciembre y acordar el formato JSON entre módulos. | Daniel Gómez | El 9 de diciembre algún eslabón de la cadena no funciona con datos de prueba. | Abierto |
| R-18 | 🔴 | Mitigar | Quitar secrets.h del control de versiones, dejar un secrets.example.h, rotar la clave del WiFi y las de Firebase y revisar con un buscador de secretos en cada Pull Request. | Santiago Avalo | Aparecen registros que el nodo no envió, hay un aviso de uso anómalo en Firebase o el buscador de secretos encuentra una clave. | Materializado |
| R-02 | 🟠 | Mitigar | Precalentar el sensor antes de cada sesión, registrar la línea base en aire limpio, usar un tiempo fijo de acumulación y reportar la comparación aunque no haya aporte (Acta §7). | Santiago Avalo | La línea base en aire limpio cambia más de 10 % entre dos sesiones consecutivas. | Abierto |
| R-05 | 🟠 | Mitigar | Definir un esquema JSON cerrado, aplicar la capa de reglas que bloquea decisiones absurdas, usar la temperatura mínima y repetir la prueba de 20 corridas en cada cambio de prompt o de tabla. | Daniel Gómez | Menos de 18 de 20 repeticiones dan la misma acción, o una respuesta no cumple el esquema JSON. | Abierto |
| R-10 | 🟠 | Mitigar | Escribir la guía de etiquetado con fotos de ejemplo antes de etiquetar, etiquetar de forma independiente y sin ver el índice de COV, y calcular el acuerdo y el kappa ponderado. | Edward Pinto | El acuerdo ±1 etapa calculado sobre las sesiones etiquetadas es menor que 90 %. | Abierto |
| R-11 | 🟠 | Mitigar | Enviar la tabla de contexto y la base de conocimiento agronómica (KAN-16) a Isabella Agudelo y a Fenibal Botero y Beto Avalo (Acta §6) y marcarla como validada solo con su confirmación escrita. | Santiago Avalo | Faltan 5 días para la demo y la tabla sigue sin confirmación del cliente. | Abierto |
| R-13 | 🟠 | Mitigar | Registrar los tokens de cada llamada (RNF18), guardar respuestas de prueba y dejar configurado un segundo proveedor de LLM como alterno. | Daniel Gómez | Se consume el 80 % de la cuota o la API devuelve errores de límite. | Abierto |
| R-15 | 🟠 | Mitigar | Revisar cada día la cobertura de etapas, escalonar la compra de bananos y reportar la cobertura real sin simular seguimiento (Cronograma). | Edward Pinto | Alguna etapa tiene menos de 5 bananos con sesiones etiquetadas. | Abierto |
| R-03 | 🟠 | Mitigar | Mantener el contenedor oscuro con LED propio, calibrar con blanco/gris antes de cada sesión y promediar varias tomas por banano (zonas superior, media e inferior). | Edward Pinto | La desviación entre las tomas de una misma sesión supera 15 % en algún canal de color. | Abierto |
| R-04 | 🟠 | Mitigar | Reenviar las tomas del buffer al reconectar, descartar duplicados por ID de toma y revisar cada semana el conteo recibidas ÷ programadas. | Santiago Avalo | En una semana se reciben menos del 95 % de las tomas programadas. | Abierto |
| R-16 | 🟠 | Escalar | Pedir cada validación con fecha límite escrita y, si pasan 5 días hábiles sin respuesta, escalar al docente (patrocinador) dejando registrado el bloqueo. | Jorman Botero | Una solicitud de validación lleva 5 días hábiles sin respuesta. | Abierto |
| R-19 | 🟠 | Mitigar | Registrar cada viernes las horas semanales por persona y por paquete en una hoja compartida. | Jorman Botero | Llega el viernes y falta el registro de horas de alguna persona. | Abierto |
| R-09 | 🟠 | Mitigar | Documentar en el README la instalación, la calibración y el entrenamiento, y hacer que una segunda persona los reproduzca desde cero. | Santiago Useche | Una tarea de hardware o de ML queda bloqueada más de 3 días por ausencia de su responsable. | Abierto |
| R-12 | 🟠 | Evitar | Cambiar el plan: mostrar al cliente los mockups y el dashboard parcial en cada hito y congelar el alcance según el acta (cambios solo con aprobación escrita del patrocinador). | John Londoño | El cliente pide un cambio en una pantalla que ya había aprobado. | Abierto |
| R-14 | 🟠 | Transferir | Usar servicios gestionados cuya disponibilidad asume el proveedor, sin servidores propios, y preparar una copia local de respaldo del dashboard con datos de ejemplo. | Jorman Botero | El panel de la nube muestra más del 80 % de la cuota o aparece un aviso de cobro. | Abierto |
| R-07 | 🟢 | Aceptar | Aceptar el riesgo residual con una prueba mínima: ejecutar las 10 preguntas de prueba (RF29) antes de cada demo; un banco más amplio cuesta más que el costo esperado. | Santiago Useche | El chatbot da un valor que no existe en la base de datos en alguna de las 10 preguntas. | Abierto |
| R-06 | 🟢 | Aceptar | Aceptar conscientemente: el usuario repite la descarga. El costo esperado es menor que el de construir una verificación de integridad. | John Londoño | Un usuario reporta que el archivo descargado no abre. | Abierto |

## 7. Reserva de contingencia

La reserva se deriva de la suma de los costos esperados de los riesgos **aceptados**, que son los que no tienen respuesta activa:

| Riesgo aceptado | P | Impacto (h) | Costo esperado |
|---|:-:|:-:|:-:|
| R-06 | 30 % | 4 | 1,2 h |
| R-07 | 50 % | 5 | 2,5 h |
| **Reserva de contingencia** | | | **3,7 h** |

Equivale al 1,7 % de las 215 h previstas en el cronograma y se mantiene como holgura dentro de "Integración, pruebas y documentación".

## 8. Monitoreo

- Cada viernes, en la reunión semanal, se revisan los **disparadores** de los riesgos rojos y ámbar y se actualiza el **estado** (abierto, en vigilancia, materializado, cerrado).
- Si un disparador se activa, el responsable avisa al gerente el mismo día y se ejecuta la acción concreta del plan.
- Un riesgo se **cierra** cuando pasa la fecha en que podía ocurrir (por ejemplo, la demo del 16 de diciembre) o cuando su causa desaparece.
- Los riesgos materializados se dejan en el registro con lo que se hizo y cuánto costó, para el informe final.
