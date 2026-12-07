# OGR InfraBlock

Programa de escritorio de la suite [OpenGeoRock](https://opengeorock.org) para
el análisis de estabilidad de **cuñas en excavaciones subterráneas** (túnel de eje cualquiera o pozo vertical) formadas por tres familias de juntas: cuñas de perímetro y de frente, FS, presión de sostenimiento necesaria, sostenimiento, agua, sismo, tensiones in situ, probabilístico y orientación óptima del túnel.

Se apoya en **OGR CoreBlock** (núcleo compartido de bloques de roca) y en
**OGR GUI** (interfaz común de la suite).

> **Estado:** primeros pasos. Se construye la spec 001 (ventana, fichero de
> proyecto `.ogrib`, deshacer, ajustes, idiomas y temas); la excavación, las
> juntas y las cuñas llegan con las siguientes. El trabajo está definido en
> `spec/` y se hace spec a spec, con cada una aprobada.

Para arrancarlo, con el `.venv` del repositorio (Python 3.11 o posterior):

```bash
python -m pip install -e ".[mcp]"
python -m ogr_infrablock [proyecto.ogrib …]
```

Mientras OGR CoreBlock no publique su primera etiqueta, se instala con
`--no-deps` y se corre contra su árbol, como dice [`AGENTS.md`](AGENTS.md).

El contrato de trabajo está en [`AGENTS.md`](AGENTS.md) y la constitución en
[`spec/constitution/`](spec/constitution/).

Licencia AGPL-3.0-or-later. © 2026 Samuel Sáez López (UPCT).
