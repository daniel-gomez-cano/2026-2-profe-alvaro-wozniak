# Informe de concordancia entre etiquetadores

- Etiquetador A: `A.csv` (Edward Pinto); B: `B.csv` (Santiago Avalo).
- Sesiones etiquetadas por ambos: **54** de 54 vistas en cualquiera de los dos (100.0 %).
- Acuerdo exacto: **74.1 %**.
- Diferencia <= 1 etapa: **100.0 %** (meta >= 90 %: CUMPLE).
- Kappa ponderado cuadratico: **0.895** (se reporta, sin umbral).

## Matriz de confusion (filas = A, columnas = B)

| A \ B | E1 | E2 | E3 | E4 |
|---|---:|---:|---:|---:|
| E1 | 10 | 2 | 0 | 0 |
| E2 | 1 | 11 | 1 | 0 |
| E3 | 0 | 1 | 8 | 4 |
| E4 | 0 | 0 | 5 | 11 |

_Generado el 4-dic-2026 con `Archivos Varios/concordancia.py` (PR #20) sobre `Etiquedo/etiquetador_A.csv` y `Etiquedo/etiquetador_B.csv`._
