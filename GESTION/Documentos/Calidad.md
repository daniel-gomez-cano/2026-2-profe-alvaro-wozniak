# Plan de Calidad del proyecto Bananin

*Versión del 1 de diciembre de 2026 · Equipo: Daniel Gómez Cano (gerente), Santiago Avalo Monsalve, Edward Pinto, Santiago Useche, John Londoño y Jorman Botero.*

**Calidad para nosotros** no es tener más funciones, sino cumplir lo que esperan los interesados del Acta (§5) con pocas funciones bien terminadas. Cada atributo sale de un criterio de éxito y tiene un umbral medible.

## 1. Atributos de calidad

| Atributo | Estándar (umbral) | Cómo se verifica | Quién y cuándo | Si falla |
|---|---|---|---|---|
| **Exactitud del clasificador** (docente y cliente) | ≥ 85 % de coincidencia ±1 etapa en bananos no vistos; se reporta también la exacta (RNF03) | Script de evaluación con partición por banano y matriz de confusión en el repo | Santiago Avalo, en cada reentrenamiento y al cerrar H4 (2 dic) | No se integra al backend; se ajusta en máximo 3 días; si no se llega, se reporta el valor real (riesgo R-01) |
| **Fiabilidad de la captura** (cliente) | ≥ 95 % de las tomas programadas recibidas con ambos sensores en 7 días continuos (RNF01) | Conteo recibidas ÷ programadas en la base de datos | Edward Pinto, cada viernes durante la captura | Las tomas incompletas se marcan no válidas y se repiten; se revisa conexión y buffer |
| **Consistencia del LLM** (cliente) | Misma acción en ≥ 18 de 20 repeticiones; 100 % de JSON válido; ≥ 10 de 12 escenarios correctos (RNF05–07) | Script de repetición, validador de esquema y tabla de 12 escenarios | Daniel Gómez, al cerrar H4 y con cada cambio de prompt, tabla o reglas | No se publica en el dashboard; se baja la temperatura, se endurecen esquema y reglas y se repite |
| **Reproducibilidad y seguridad** (operador) | 0 claves en el repositorio y archivo de configuración de ejemplo (RNF12); una persona ajena instala y lee de punta a punta solo con el README (RNF17) | Buscador de secretos en cada Pull Request; prueba con persona ajena | Revisor de cada PR (secretos); Santiago Useche coordina la prueba antes de H5 (16 dic) | El PR no se mezcla; la clave expuesta se rota el mismo día; se corrige el README y se repite la prueba |

## 2. Definición de terminado

Un paquete de la EDT está **terminado** solo si cumple las cinco condiciones, sin excepciones:

1. Cumple su **criterio de aceptación** de la EDT, escrito antes de empezar.
2. Tiene **pruebas** y pasan.
3. **Otra persona lo revisó** y lo aprobó (no quien lo escribió).
4. Está **integrado** en la rama principal (`main`).
5. Está **desplegado** donde alguien lo pueda ver funcionando (nodo transmitiendo, dashboard en su URL o demo).

Acordada por todo el equipo el 2 de diciembre del 2026; publicada en este repositorio y en el tablero del equipo.

## 3. Prácticas que el equipo se compromete a sostener

- **Definición de terminado:** media hora, una sola vez; evita que "terminado" signifique cosas distintas para cada uno.
- **Revisión entre pares antes de mezclar:** ya la hacemos; los 10 Pull Requests mezclados hasta hoy (#1 a #6 y #8 a #11) los mezcló alguien distinto de su autor. Cuesta unos 15 minutos por cambio.
- **Una prueba con una usuaria real por entrega:** 20 minutos con Isabella Agudelo en cada hito, para validar que la recomendación le sirve.

No adoptamos integración continua: no cabe en el tiempo que queda (hasta el 16 dic, unas 8 h por semana por persona) y preferimos sostener tres prácticas a abandonar cuatro.

## 4. Métricas

*Defecto:* comportamiento que incumple el criterio de aceptación o un requisito del paquete; se registra como *issue* con la etiqueta `defecto`.

| Métrica | Cómo se mide | Meta y alerta | Quién registra | Cada cuánto |
|---|---|---|---|---|
| **Defectos que llegan al usuario** | Defectos que reportan la cliente o el docente, o que se ven en una demo, tras dar un paquete por terminado | Meta: 0 en la demo final; alerta con más de 2 abiertos | Santiago Useche | Después de cada demo o validación |
| **Defectos encontrados por entrega** | Defectos y correcciones pedidas en la revisión de cada Pull Request | Alerta si sube dos semanas seguidas | Daniel Gómez | Cada viernes |
| **Tiempo de corrección de un defecto** | Días entre abrir y cerrar el *issue* `defecto` | Meta: ≤ 3 días; alerta si el promedio pasa de 5 | Jorman Botero | Cada viernes |

No usamos la cobertura de pruebas como métrica: se puede inflar sin verificar nada.
