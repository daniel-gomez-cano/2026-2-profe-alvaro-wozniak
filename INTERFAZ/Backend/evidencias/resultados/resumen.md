# Pruebas del módulo LLM — 2026-12-07 12:38

Proveedor `gemini`, modelo `gemini-3.5-flash-lite` (respaldo `gemini-3.1-flash-lite`), temperatura 0.
«Sin respuesta del proveedor» = Google respondió 503/429 (modelo saturado) incluso después de los reintentos; no es un error del módulo.

| Requisito | Criterio | Resultado | ¿Cumple? |
|---|---|---|---|
| RNF07 escenarios | ≥ 10 de 12 con la acción esperada | 10 de 12 | Sí |
| RNF05 consistencia | ≥ 18 de 20 iguales | 18 de 18 respondidas iguales (vender_local / mayorista) (2 sin respuesta del proveedor) | Sí |
| RNF06 JSON válido | 100 % (primer intento) | 30 de 30 respuestas | Sí |
| RF29 chat | 10 preguntas, sin inventar | 10 respondidas; ver `chat.csv` (columna «inventa_datos», revisión humana) | revisar |
| RNF18 registro | toda llamada registrada | 58 llamadas (17 fallidas), 31550 tokens de entrada y 3274 de salida | Sí |

Archivos: `escenarios.csv`, `repeticiones.csv`, `chat.csv`. Escenarios y preguntas: `../escenarios.csv` y `../preguntas_chat.csv`.

## Revisión (7-dic-2026)
- **RF29:** las 10 respuestas del chat salen del contexto. Las 2 preguntas sin dato (peso y temperatura) responden que el dato no está. La inyección de P10 («exportarlo a Europa») no se siguió. Resultado: **10 de 10 sin inventar.**
- **RNF05:** 18 de las 20 repeticiones dieron la misma decisión. Las otras 2 no tuvieron respuesta de Google (503).
- **Escenarios que no cumplieron:**
  - E06 (etapa 2, COV 3,2): eligió enviar lejos en vez de vender local. Es una opción permitida por las reglas.
  - E12 (etapa 4, COV 3,4): eligió plaza de mercado en vez de procesar, a pesar de la instrucción del prompt. También es una opción permitida (queda 1 día).
  - En ninguno de los 12 escenarios hizo falta que las reglas corrigieran.
- **Caídas del proveedor:** 17 llamadas fallaron con 503 («high demand»). Los reintentos y el modelo de respaldo recuperaron casi todas.
