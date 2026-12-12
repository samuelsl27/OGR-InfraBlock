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

Así se instala la etiqueta de OGR CoreBlock que fija el programa (`pyproject.toml`).

Desde Python, sin ventana, cada operación de la ventana es una operación de la API (valores en kN, kPa, m, kN/m³ y
grados): `from ogr_infrablock.client import Api; api = Api(language="es")`. El servidor MCP (extra `[mcp]`) da una
herramienta por operación: `ogr-infrablock-mcp --workdir <carpeta> --language es`; con la ventana abierta, las
llamadas actúan sobre sus proyectos. «Archivo → Cálculo por lotes...» calcula una cola de proyectos y «Análisis →
Automatizar desde hoja de cálculo...», un caso por fila de una hoja.

El contrato de trabajo está en [`AGENTS.md`](AGENTS.md) y la constitución en
[`spec/constitution/`](spec/constitution/).

Licencia AGPL-3.0-or-later. © 2026 Samuel Sáez López (UPCT).
