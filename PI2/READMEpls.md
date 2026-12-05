## Proyecto Integrador II

_Archivo de ESTADO para la materia que dice arriba, si quieren usarlo para ayudarme a llevar registro del estado de los proyectos se los agradecería, básicamente ponen su tarea, una descripción pequeña, qué porcentaje de terminado llevan, hasta qué día es y el/los responsable/s que están trabajando en esa tarea._

## Proyecto embebido (submódulo)

El firmware del ESP32 vive en su propio repositorio y está enlazado aquí como submódulo de Git:

- Ruta: `PI2/iot-mqtt-tls`
- Repositorio: <https://github.com/Edward-Pinto/iot-mqtt-tls>
- Commit fijado: `a091f1b`

Clonar el proyecto completo incluyendo el submódulo:

```bash
git clone --recurse-submodules git@github.com:daniel-gomez-cano/2026-2-profe-alvaro-wozniak.git
```

Si ya tienes el repositorio clonado:

```bash
git submodule update --init --recursive
```

Para actualizar el firmware a un commit nuevo del repositorio embebido:

```bash
git -C PI2/iot-mqtt-tls pull
git add PI2/iot-mqtt-tls
git commit -m "Actualizar firmware embebido"
```

- P1: Codelab 1 - Leer el codelab sobre  - 100% - 09/2026 _todos_
- P2: Codelab 2 - Leer codelab sobre - 100% - 09/2026 _todos_
- P3: Google Colab 1 - Falta entregar link al correo del profe - 09/2026 90%
- P4: Google Colab 2 - Ni idea ya investigo - 0% - 7/10/2026 _todos_
- P3: Estudiar para test - Entrega el link de un notebook de Colab, calificado contra la rúbrica. - 0% - 7/10/2026 _todos_
- Próximamente...

