# Estructura de desglose de la organización (OBS) del proyecto Bananín

La OBS muestra quién responde por cada parte del trabajo. Cada unidad se cruza con los paquetes de la EDT (`EDT_Bananin_criterios_RACI.md`) y las actividades del cronograma v2 (`Cronograma y Planificacion/Cronograma.md`).

## Organigrama del proyecto

```mermaid
flowchart TB
  DOC["Docente · Álvaro Salazar V.<br/>Evalúa y es informado"]
  PAT["Patrocinador · Edward Pinto<br/>Aprueba los cambios de alcance (CR-01, CR-02)"]
  CLI["Cliente · Isabella Agudelo<br/>Valida la tabla de destinos (RF19)"]
  EXP["Experto · Fenibal Botero, bodeguero<br/>Valida la escala E1–E4"]
  GER["Gerente del proyecto · Daniel Gómez<br/>Plan, seguimiento EVM, integración"]
  HW["Hardware y firmware<br/>Edward Pinto · Santiago Avalo"]
  NUBE["Nube y datos en AWS<br/>Santiago Avalo"]
  ML["Datos y modelo<br/>John Londoño · Edward Pinto"]
  BE["Backend y LLM<br/>Daniel Gómez · Santiago Useche"]
  FE["Interfaz web<br/>Santiago Useche"]
  PC["Planeación y control<br/>Jorman Botero"]
  DOC -.- PAT
  PAT --> GER
  CLI -.- GER
  EXP -.- GER
  GER --> HW
  GER --> NUBE
  GER --> ML
  GER --> BE
  GER --> FE
  GER --> PC
```

Flechas continuas: línea de responsabilidad. Líneas punteadas: interesados externos que el gerente consulta o informa.

## Unidades, responsables y trabajo asignado

| Unidad de la OBS | Responsable (R) | Apoyo | Paquetes de la EDT | Actividades del cronograma v2 |
|---|---|---|---|---|
| Gerencia del proyecto | Daniel Gómez | Jorman Botero | 0 y 4 (gestión, integración y entrega) | A01, A21, A18 |
| Hardware y firmware | Edward Pinto | Santiago Avalo | 2.1.1 Sensor | A02, A03, A06 |
| Nube y datos en AWS | Santiago Avalo | Daniel Gómez | 2.1.1 Sensor (transmisión) | A19, A04 |
| Datos y modelo | John Londoño | Edward Pinto, Santiago Avalo | 2.1.2 Modelo determinista | A07, A08, A09, A10, A12, A05 |
| Backend y LLM | Daniel Gómez | Santiago Useche | 2.2.1 Modelo no determinista, 3.2 LLM del chat | A11, A15, A20 |
| Interfaz web | Santiago Useche | Daniel Gómez | 1.1–1.4 Historial, 2.1.3, 2.2.2, 3.1 | A13, A14, A16, A17 |
| Planeación y control | Jorman Botero | Daniel Gómez | Cronograma, presupuesto, horas (KAN-31, KAN-60) | Seguimiento EVM |

**Interesados externos:** Isabella Agudelo (cliente) y Fenibal Botero (experto) se consultan para validar la tabla de contexto y la escala de etapas; ambos aprobaron por escrito el 9-dic. El docente es informado en cada entrega.
