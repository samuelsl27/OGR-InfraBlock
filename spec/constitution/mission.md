# Misión

> Borrador (2026-12-06), pendiente de aprobación de la propietaria.

OGR InfraBlock es el programa de la suite OpenGeoRock para el análisis de
estabilidad de **cuñas en excavaciones subterráneas** (túnel de eje cualquiera o pozo vertical) formadas por tres familias de juntas: cuñas de perímetro y de frente, FS, presión de sostenimiento necesaria, sostenimiento, agua, sismo, tensiones in situ, probabilístico y orientación óptima del túnel.

Toma como referencia de comportamiento el programa comercial evaluado el
2026-12-06 (análisis privado en `../Referencias/`): iguala lo que hace y evita
lo que el análisis señala como mejorable (lecturas en ese análisis). Lo que es
común con el otro programa de bloques lo calcula OGR-CoreBlock.

## Objetivos

1. Una **sección de excavación** dibujada, por coordenadas, por plantilla o desde DXF, extruida a lo largo de un eje de orientación cualquiera, o un pozo vertical; superficie del terreno y planos de truncamiento (specs 002, 003, 006).
2. Las **cuñas de perímetro y de frente** de tres juntas (y el análisis de todas las ternas cuando hay más), con su FS, modo, fuerzas y presión de sostenimiento necesaria (specs 004, 005).
3. **Agua, sismo y tensiones in situ** (cálculo de la sección por elementos de contorno 2D) (specs 003, 007, 008).
4. **Sostenimiento** de perímetro y de frentes: mallas y bulones sueltos, gunita, presión (spec 009).
5. **Vistas** de sección, estereográfica, 3D, por cuña y de frente, con la orientación del túnel siempre a mano (spec 011).
6. **Probabilístico** por tramo de perímetro y **orientación óptima del túnel** (specs 012, 013).
7. **Informe, API, servidor MCP, lotes y automatización** (specs 014, 015).

## No objetivos

Tensión-deformación de la masa de roca (OGR FEM2D); sostenimiento por curva de convergencia-confinamiento; cuñas de más de tres planos además de la excavación (bloques generales de la teoría de bloques), en la serie 0.x.

## Principios y UX

Los principios son los de OGR-CoreBlock
(`../../CoreBlock/OGR-CoreBlock/spec/constitution/principles.md`), más los de
[`principles.md`](principles.md). La guía de interfaz es la de Block, concretada
en [`guia-de-interfaz.md`](guia-de-interfaz.md).
