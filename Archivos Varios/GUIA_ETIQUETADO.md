# Guía y protocolo de etiquetado E1–E4

**Estado:** borrador v0.1. Pendiente de agregar las fotos reales de ejemplo y de la confirmación del bodeguero (secciones 5 y 6).
**Responde a:** RF07, RNF16, tarea A05 del cronograma.

## 1. Qué se etiqueta

Se etiqueta **una etapa por sesión**, no por toma. Una sesión es un banano en un día: la pareja (`id_banano`, `dias`) del dataset. Las 3 tomas (top, mid, bot) de esa sesión comparten la misma etiqueta.

La etapa se decide **solo por el color de la cáscara**, mirando el banano (no los datos de los sensores).

## 2. Escala (la misma que usa el firmware, `main.cpp`)

| Etapa | Nombre en el firmware | Criterio visual (borrador, a validar) |
|---|---|---|
| **E1** | 1 verde | Cáscara completamente verde, sin rastro de amarillo. |
| **E2** | 2 verde con amarillo | Verde dominante con zonas amarillas visibles; el amarillo no pasa de la mitad de la superficie. |
| **E3** | 3 pintón | Amarillo dominante con verde residual, sobre todo en los extremos y las aristas. |
| **E4** | 4 maduro | Amarillo uniforme, sin verde; pueden aparecer pecas marrones pequeñas. |

**Deteriorado.** No es una etapa. Es una marca aparte (columna `podrido` del dataset: 1 si la cáscara muestra manchas marrones extensas o zonas blandas/oscuras que cubren una parte grande de la superficie; 0 en otro caso). Sigue el Acta: es solo una etiqueta operativa visual y no implica conclusión sobre inocuidad. Un banano deteriorado se etiqueta igualmente con su etapa de color (normalmente E4).

**Casos dudosos.** Si dudas entre dos etapas, elige la **menos madura** y anota la duda en la columna de observaciones del equipo. No consultes al otro etiquetador ni al equipo.

## 3. Procedimiento

1. Mismo lugar y misma luz para todas las sesiones; sin flash ni luz amarilla.
2. Cada etiquetador mira el banano por su cuenta, sin ver la etiqueta del otro.
3. **No se consulta el índice de COV ni ningún dato de sensores** al etiquetar (RNF16). La plantilla no incluye esas columnas.
4. Cada etiquetador llena **su propio archivo**: `PI2/Banano-iot/etiquetas/etiquetador_<NOMBRE>.csv`, con las columnas `id_banano, dias, estado, etiquetador, fecha`.
5. Para generar la plantilla: `python scripts/plantilla_etiquetas.py <NOMBRE>` (desde `PI2/Banano-iot`).
6. Un archivo por persona, sin editar el del otro. El 100 % de las sesiones debe quedar con etiqueta (RF07).

## 4. Cómo se mide el acuerdo

Con `python scripts/concordancia.py etiquetas/etiquetador_A.csv etiquetas/etiquetador_B.csv` se genera `informes/concordancia.md` con el % de sesiones con diferencia ≤ 1 etapa (meta ≥ 90 %, RNF04), el kappa ponderado cuadrático (se reporta, sin umbral) y la matriz de confusión.

## 5. Fotos de ejemplo 

| Etapa | Foto 1 | Foto 2 |
|---|---|---|
| E1 | E1_a.jpg | E1_b.jpg |
| E2 | E2_a.jpg | E2_b.jpg |
| E3 | E3_a.jpg | E3_b.jpg |
| E4 | E4_a.jpg | E4_b.jpg |
| Deteriorado | Deteriorado_a.jpg | Deteriorado_b.jpg |

## 6. Validación de la escala por el bodeguero (pendiente)

| Campo | Valor |
|---|---|
| Revisó | Fenibal Botero Giraldo (bodeguero/acopiador) |
| Fecha de revisión | pendiente |
| Forma de evidencia (mensaje, acta o firma) | pendiente |
| Cambios que pidió a la escala | pendiente |
| Versión de la guía revisada | pendiente |

Esta sección se llena **antes** de la primera sesión etiquetada. Si el bodeguero pide cambios, se actualiza la tabla de la sección 2 y se sube una nueva versión.
