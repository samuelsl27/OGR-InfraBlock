# Spec 014 — Informe y exportación

> Estado: borrador (2026-12-06)

## Dependencias

> **Se comprueban antes de empezar cualquier fase de esta spec** (clarificación,
> plan, tareas, implementación), como dice la regla 10 de `AGENTS.md`. Si una
> dependencia **dura** no está hecha, no se empieza: se avisa a la propietaria
> con la lista de lo que falta. Una **blanda** no bloquea: la spec se hace sin
> ella y la conecta cuando llega (el plan dice cómo). Antes del plan, además, la
> spec se **reevalúa** contra el estado actual del código y de las specs de las
> que depende (`/sdd-clarify`): el software avanza y lo escrito hoy puede haber
> quedado atrás.

Fase 5 del roadmap de Block (`../../00_ROADMAP.md` desde la carpeta del
repositorio; no se versiona).

| Dependencia | Dónde | Tipo | Hecha cuando |
|---|---|---|---|
| I-005 Cuñas de perímetro y de frente | este repositorio | **dura** | `005-cunas-de-perimetro-y-de-frente` está en `spec/completed/` y marcada en el roadmap («Hecho») |
| I-011 Vistas | este repositorio | **dura** | `011-vistas` está en `spec/completed/` y marcada en el roadmap («Hecho») |

La necesitan (dependencia dura): I-015.

Última reevaluación: ninguna todavía (se hace con `/sdd-clarify` antes del plan,
y otra vez si cambia alguna dependencia).

## Contexto y objetivo

El resultado de un análisis de cuñas acaba en un anejo de cálculo. El programa de referencia tiene un
«Info Viewer»: un informe HTML en otra pestaña con resumen del proyecto, datos generales, sismo,
escalado, juntas, propiedades, bulones, gunita, resumen del sostenimiento de perímetro y de frentes e
información de cuñas con los campos elegidos (los mismos del panel), que se guarda, imprime, copia o
abre en el navegador; además exporta la geometría 3D a DXF, imágenes, datos a otro programa suyo y
hojas de cálculo desde el analizador y el probabilístico (análisis de interfaz del programa de
referencia, `../Referencias/`, capturas 010, 070–075; su ayuda, «Info Viewer», «Exporting a 3D DXF
File» y «Export»). Esta spec define el informe y las salidas de datos. Las imágenes de vistas son de la
spec 011, el DXF 2D de la 002, las listas del analizador y del barrido de las 004 y 013, y los datos
del probabilístico de la 012: aquí se reúnen en el informe y se fijan los formatos comunes.

## Usuarios / actores

- Geotécnico que redacta el anejo de estabilidad de cuñas.
- Revisor que necesita todos los datos de entrada para repetir el cálculo.
- Otros programas de la suite y hojas de cálculo que reciben los datos.

## Historias de usuario

- H1: Como geotécnico quiero un informe con los datos de entrada, el sostenimiento y la tabla de
  cuñas con los campos que elija, listo para el anejo.
- H2: Como revisor quiero que el informe diga todo lo que cambia el número (tensiones, filtros,
  escalado, semilla, norma).
- H3: Como geotécnico quiero la tabla de cuñas en una hoja de cálculo.
- H4: Como delineante quiero la excavación, las cuñas y los bulones en un DXF 3D.

## Requisitos funcionales (EARS)

**Informe**

- **RF-1** (ubicuo): EL SISTEMA tendrá «Info Viewer»/«Informe» (Ctrl+I) como vista del proyecto, que
  se actualiza al recalcular.
- **RF-2** (ubicuo): EL SISTEMA incluirá en el informe, por este orden: resumen del proyecto (título,
  autor, empresa, fecha, comentarios, fichero, versión del programa y de OGR-CoreBlock, unidades, tipo
  y modo de análisis, cuñas calculadas), datos generales (eje, longitud, FS de diseño, pesos, tamaño
  mínimo), sismo, sección y superficies, juntas y terna, propiedades de junta, agua, tensiones in
  situ, escalado y filtros, propiedades de bulón y de gunita, resumen del sostenimiento de perímetro
  y de frentes, e información de cuñas.
- **RF-3** (ubicuo): EL SISTEMA omitirá del informe los apartados que no se usen y dirá en el resumen
  que no se usan (p. ej. «Sin agua»).
- **RF-4** (ubicuo): EL SISTEMA dará en la información de cuñas una tabla con los campos elegidos en
  «Filter Wedge Info»/«Campos de cuñas» (los de la spec 005) y permitirá elegir qué apartados salen
  («Filter Headings»/«Apartados»), guardando las dos selecciones con el proyecto.
- **RF-5** (ubicuo): EL SISTEMA marcará en el informe todo lo que solo puede subir el FS (tensiones
  in situ, sostenimiento pasivo, cohesión, escalado) junto a los FS afectados y dará el FS sin ello.
- **RF-6** (estado): MIENTRAS el análisis sea probabilístico, EL SISTEMA incluirá en el informe el
  método, las muestras, la semilla usada, las variables con sus distribuciones, los datos de las
  cuñas medias (o de la muestra elegida) y el resumen de roturas.
- **RF-7** (ubicuo): EL SISTEMA incluirá en el informe, si el usuario lo elige, imágenes de las vistas
  abiertas (sección, 3D, estereográfica, diseñadores, gráficos).
- **RF-8** (ubicuo): EL SISTEMA generará el informe en el idioma activo y con las unidades del
  proyecto.

**Salidas del informe**

- **RF-9** (ubicuo): EL SISTEMA guardará el informe como HTML autocontenido y como PDF, lo imprimirá
  con vista previa, lo copiará al portapapeles y lo abrirá en el navegador del sistema.

**Exportación de datos**

- **RF-10** (ubicuo): EL SISTEMA exportará la tabla de cuñas (todos los campos o los elegidos, una fila
  por cuña, una columna por campo con su unidad) a CSV y a hoja de cálculo (.xlsx).
- **RF-11** (ubicuo): EL SISTEMA exportará a hoja de cálculo el libro completo del proyecto: datos
  generales, tensiones, juntas y propiedades, sostenimiento y una hoja por cuña, el mismo libro que
  produce el cálculo por lotes (spec 015).
- **RF-12** (ubicuo): EL SISTEMA exportará a DXF 3D la excavación, las cuñas y los bulones visibles
  (según la visibilidad de las vistas), cada clase y cada cuña en su capa con nombre.
- **RF-13** (ubicuo): EL SISTEMA dejará elegir para el DXF 3D coordenadas locales (sección en XY, eje
  en Z) o globales (Este, Norte, cota) aplicando la orientación del eje.
- **RF-14** (ubicuo): EL SISTEMA exportará los datos del proyecto para otros programas de la suite en
  un JSON documentado con sección, eje, juntas con sus propiedades y peso específico.

## Requisitos no funcionales

- Validación: para el Tutorial 01, la tabla del informe y la exportada a CSV contienen los mismos
  números que la lista de cuñas con las mismas cifras (test de igualdad); el DXF 3D, leído con una
  biblioteca de DXF, devuelve los vértices de cada cuña con error < 1e-9 m y su volumen recalculado
  coincide con el de la spec 005 a 1e-9 relativo; las coordenadas globales del DXF, giradas de vuelta,
  dan las locales.
- Rendimiento: el informe completo del Tutorial 01 se genera en menos de 2 s; con imágenes, menos de
  5 s.
- Formatos abiertos: HTML, PDF, CSV (UTF-8, separador y decimal según el idioma o fijos a elegir),
  .xlsx, DXF, JSON.
- API: generar el informe y cada exportación son operaciones de la API (spec 015). Idiomas EN/ES.
- Ningún nombre del programa de referencia en el informe ni en los ficheros exportados (regla 9).

## UX

Guía de interfaz (`spec/constitution/guia-de-interfaz.md`): B5 (FS mínimo y crítico destacados en el
informe), B11 (lo favorable marcado: RF-5), B12 (unidad en cada columna: RF-10), lo que no se hace
(presentar un FS sin decir qué fuerzas favorables incluye).

- [ ] La acción está en un menú y en el buscador de órdenes.
- [ ] Lo deshabilitado dice por qué.
- [ ] Cada número lleva su unidad o criterio.
- [ ] Los colores de cuñas del informe coinciden con los de las vistas y se distinguen sin color.
- [ ] Se lee entero en español e inglés, en tema claro y oscuro (el informe impreso, siempre claro).

## Casos límite

- Proyecto sin cuñas válidas: el informe sale con los datos y «No se forman cuñas» y el motivo.
- Campos de cuñas sin ninguno elegido: se avisa y se usa el conjunto por defecto.
- Hoja de cálculo abierta por otro programa al exportar: se dice y no se pierde nada.
- Nombres de capa DXF con caracteres no admitidos: se sustituyen y se avisa.
- Cuñas recortadas o escaladas en el DXF 3D: se exporta la forma final.

## Fuera de alcance

- Edición del informe dentro del programa (se exporta y se edita fuera).
- Plantillas de informe personalizables.
- Imágenes de vistas en sí (spec 011).

## Criterios de finalización

- Todos los RF con su test en verde y la suite entera en verde.
- Informe del Tutorial 01 en HTML y PDF en los dos idiomas, revisado a mano; DXF 3D abierto en un
  programa de CAD.

## Dudas abiertas

- [NECESITA ACLARACIÓN: ¿qué programas de la suite reciben datos (RF-14)? Por ejemplo, la sección y
  las juntas para un modelo de OGR FEM2D, o las propiedades de junta desde OGR Data.]
- [NECESITA ACLARACIÓN: ¿el PDF se genera desde el HTML con Qt o con otra biblioteca (decisión del
  plan, pero afecta a la licencia)?]
- [NECESITA ACLARACIÓN: ¿.xlsx como formato obligatorio (necesita una dependencia) o basta CSV?]
