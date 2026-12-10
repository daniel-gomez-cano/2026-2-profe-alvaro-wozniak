# Guion de la demo de Bananín (16-dic-2026)

Duración sugerida: 12–15 minutos. Idea central: **un banano entra a la bodega, el sensor lo lee y en un minuto el sistema dice cuántos días le quedan, a dónde conviene venderlo, a quién y por qué.**

## 0. Preparación

### El día anterior
- [ ] Un ensayo completo con este guion, cronometrado.
- [ ] Tres bananos de etapas distintas, etiquetados a mano con la guía (E1 verde, E3 pintón, E4 maduro). Anota su etapa en un papel: sirve para comparar en vivo.
- [ ] La ESP32 con el sensor y la cámara, el cable y la red Wi-Fi que habrá en el salón (o el hotspot de un celular). Prueba que publique.
- [ ] Cuota de Gemini: corre `python -m evidencias.correr_pruebas_llm` uno o dos días antes, no el mismo día.

### 30 minutos antes
1. Enciende la ESP32 y espera 1 minuto.
2. Abre el túnel a la base: `ssh -N -L 5434:127.0.0.1:5433 <usuario>@<IP>`. Déjalo abierto.
3. Terminal 1, en `INTERFAZ\Backend`, con `FUENTE_DATOS=base` en el `.env`: `uvicorn app.main:app --port 8000`.
4. Terminal 2, en `INTERFAZ\Frontend`: `npm run dev`.
5. Abre `http://localhost:8000/api/salud`. Debe decir `"base_de_datos":"ok"` y `"configurado":true`.
6. Abre `http://localhost:5173` en pantalla completa y deja una pestaña lista con `evidencias/resultados/resumen.md`.

### Plan B (decídelo antes de empezar, no en medio de la demo)
- **Si el sensor o la red fallan:** pon `FUENTE_DATOS=simulada` en el `.env` y reinicia la terminal 1. Todo funciona igual con lecturas reales del dataset de los 54 bananos, y la pantalla lo dice («Datos simulados»). Explícalo así: «son lecturas reales que capturamos con este mismo sensor».
- **Si Gemini falla o se agota la cuota:** no hay que hacer nada. La recomendación sale de la tabla de contexto y la tarjeta dice «Según la tabla de contexto». El chat avisa que no puede responder.

## 1. El problema (1 min)
«Una bodega de banano en el Valle (Tuluá, Buga) recibe fruta en distintas etapas de maduración. Si un banano maduro se manda en camión a Bogotá, llega dañado; si uno verde se vende hoy en la plaza, se pierde valor. Hoy esa decisión se toma a ojo. Bananín la apoya con datos.»

## 2. El sensor (1 min)
Muestra el montaje. «Una ESP32 con dos sensores: el TCS34725 mide el color de la cáscara (rojo, verde, azul y brillo) y el MQ-135 mide los gases que suelta la fruta al madurar. Publica cada 10 segundos por MQTT con cifrado TLS.»

## 3. La nube (1 min)
«Los datos llegan a un broker MQTT y un servicio en AWS los guarda en una base de series de tiempo (TimescaleDB). La base no está expuesta a Internet: solo se entra por un túnel SSH.» Si da tiempo, muestra `/api/salud`.

## 4. Medir un banano verde en vivo (2 min)
1. Escribe `DEMO-VERDE` en el campo y pulsa **Medir banano**.
2. Mientras corre la cuenta de 60 s, pon el banano en la cámara y gíralo despacio para leer varias zonas. «En este minuto el sensor toma unas 6 lecturas; cada una es una zona del banano, igual que en el dataset de entrenamiento.»
3. Al terminar, la pantalla muestra el banano.

## 5. Qué dice el sistema (3 min) — el corazón de la demo
Recorre la pantalla de arriba abajo:
- **Etapa y confianza:** «El modelo Random Forest, entrenado con 54 bananos etiquetados por dos personas (kappa 0,895), dice E1 con X % de confianza.» Compáralo con la etiqueta del papel.
- **Vida útil:** «Le quedan unos 8 días, entre 6 y 10. Ese número sale de la tabla de contexto, no del LLM.»
- **Destino y opciones de venta:** «Las reglas solo dejan pasar los destinos donde el banano llega a tiempo: el transporte más un día de margen tiene que caber en la vida útil. Dentro de esas opciones, el LLM (Gemini) elige una y explica por qué.» Lee la justificación.
- **Compradores:** «Solo nombra lugares verificados con fuente pública, empezando por Tuluá. El LLM no puede inventar empresas.»
- **Valor:** «El precio parte del boletín SIPSA del DANE.»

## 5b. Recibe, almacena, visualiza y alerta (1 min)
- **Recibe en tiempo real:** la franja de arriba dice «Sensor en línea · última lectura hace N s» y muestra el color, el Clear, el tono y el gas de la última toma. Pon y quita el banano frente al sensor: en menos de 10 s cambian los valores. Si se desconecta la ESP32, a los 60 s pasa a «Sensor sin datos» y aparece una alerta.
- **Almacena:** todo queda en TimescaleDB; la pestaña Historial lo muestra y lo descarga en CSV.
- **Alerta:** la campana cuenta las alertas activas. Al medir un banano maduro aparece en menos de 10 s un aviso «Vender o procesar hoy», con un pitido (el navegador solo deja sonar después de un clic en la página). Si la pestaña está en segundo plano y se dio permiso, sale una notificación del sistema.

## 5c. Capa de dispositivo en vivo (3 min)
- **Montaje:** la ESP32-S3, el TCS34725 (I2C, SDA 8 y SCL 9, con su LED en GPIO 5), el MQ-135 (analógico en GPIO 4) y la pantalla OLED SSD1306 (I2C, 0x3C) van fijos en la base; el banano se apoya contra el sensor de color.
- **Lectura:** la pantalla de la placa muestra el color calibrado y el ratio del gas en cada toma; el monitor serie (`pio device monitor`) muestra cada línea `-> univ/edificio1/… {json}` y si salió.
- **Transmisión:** la franja «Sensor en línea» del dashboard se actualiza cada 10 s. Evidencia numérica: `python -m evidencias.transmision --horas 24`.
- **Control remoto:** desde la campana, «Mostrar en la pantalla del sensor»; en segundos aparece «ALERT …» en la OLED durante 60 s. Las alertas críticas nuevas llegan solas.

**Arreglo necesario en el firmware (Edward):** en `src/libiot.cpp`, dentro de `receivedCallback`, donde dice `alert = data;` agregar en la línea siguiente `alertTime = millis();`. Sin eso, la placa borra la alerta en cuanto llega (salvo en su primer minuto encendida). Subir con `pio run -t upload` o por OTA.

## 6. Contraste: un banano maduro (2 min)
Mide `DEMO-MADURO`. Ahora el destino cambia a procesar (pulpa, panadería) o a la plaza de mercado del día. «Con un día de vida útil, mandarlo lejos ya no es una opción: las reglas lo bloquean.»

## 7. El chat (2 min)
En la pestaña **Bananín**, pregunta:
1. «¿Por qué no lo mando a Bogotá?» → explica la regla que lo descartó.
2. «¿A quién se lo puedo vender?» → solo compradores verificados.
3. «¿Cuánto pesa?» → dice que no tiene ese dato. «Responde solo con los datos guardados; si no sabe, lo dice.»

## 8. Historial (1 min)
Pestaña **Historial**: lecturas, filtros por fecha y etapa, descarga CSV. En el banano `SIM-LOTE` se ve la evolución de verde a maduro en las gráficas de tono y COV.

## 9. Evidencias (1 min)
Muestra `evidencias/resultados/resumen.md`: 12 escenarios (10 cumplen), 20 repeticiones con la misma decisión, JSON 100 % válido, 10 preguntas del chat sin inventar y registro de cada llamada al LLM. Menciona las métricas del modelo (0,58 exacta y 0,95 con ±1 etapa) y el seguimiento del proyecto (EVM y Jira).

## 10. Cierre: el valor (30 s)
«Con un sensor de bajo costo, servicios gratuitos y un minuto por banano, la bodega sabe cuánto le queda a cada fruta y a quién vendérsela antes de que se pierda. La decisión es explicable: cada número tiene una fuente y el LLM no puede salirse de las reglas.»

## Lo que hay que decir con honestidad si preguntan
- La etapa acierta exacto en 58 % de los casos y con ±1 etapa en 95 %: sirve para orientar, no reemplaza el ojo del bodeguero.
- Los días de vida útil y los factores de precio son supuestos del equipo hasta que los validen el cliente (Isabella Agudelo) y el bodeguero (Fenibal Botero).
- «Deteriorado» es una etiqueta visual; el sistema no juzga si la fruta es apta para comer.
