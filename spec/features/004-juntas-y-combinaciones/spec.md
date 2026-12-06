# Spec 004 — Juntas y combinaciones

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

Fase 3 del roadmap de Block (`../../00_ROADMAP.md` desde la carpeta del
repositorio; no se versiona).

| Dependencia | Dónde | Tipo | Hecha cuando |
|---|---|---|---|
| C-002 Orientaciones y planos | OGR-CoreBlock | **dura** | hecha en OGR-CoreBlock (roadmap «Hecho») **y** la etiqueta de OGR-CoreBlock que fija este repositorio es `v0.1.0` o posterior |
| C-005 Resistencia de juntas | OGR-CoreBlock | **dura** | hecha en OGR-CoreBlock (roadmap «Hecho») **y** la etiqueta de OGR-CoreBlock que fija este repositorio es `v0.1.0` o posterior |
| C-014 Widget de estereográfica | OGR-CoreBlock | **dura** | hecha en OGR-CoreBlock (roadmap «Hecho») **y** la etiqueta de OGR-CoreBlock que fija este repositorio es `v0.2.0` o posterior |
| C-016a Editores comunes (parte a: orientaciones y propiedades de junta) | OGR-CoreBlock | **dura** | hecha en OGR-CoreBlock (su parte a: orientaciones y propiedades de junta) (roadmap «Hecho») **y** la etiqueta de OGR-CoreBlock que fija este repositorio es `v0.2.0` o posterior |
| I-001 Ventana, proyecto y esqueleto del programa | este repositorio | **dura** | `001-ventana-proyecto-y-esqueleto` está en `spec/completed/` y marcada en el roadmap («Hecho») |
| C-007 Presiones de agua sobre una junta | OGR-CoreBlock | blanda | hecha en OGR-CoreBlock (roadmap «Hecho») **y** la etiqueta de OGR-CoreBlock que fija este repositorio es `v0.2.0` o posterior |
| C-010 Distribuciones, muestreo y resultados probabilísticos | OGR-CoreBlock | blanda | hecha en OGR-CoreBlock (roadmap «Hecho») **y** la etiqueta de OGR-CoreBlock que fija este repositorio es `v0.3.0` o posterior |
| C-011 Importación de juntas | OGR-CoreBlock | blanda | hecha en OGR-CoreBlock (roadmap «Hecho») **y** la etiqueta de OGR-CoreBlock que fija este repositorio es `v0.3.0` o posterior |

La necesitan (dependencia dura): I-005.

Última reevaluación: ninguna todavía (se hace con `/sdd-clarify` antes del plan,
y otra vez si cambia alguna dependencia).

## Contexto y objetivo

Una cuña de excavación la forman **tres** planos de junta y la superficie de la excavación (Goodman y
Shi 1985; Hoek y Brown 1980). En la práctica el levantamiento estructural da más de tres familias, y
hay que analizar cada terna y quedarse con la más desfavorable. El programa de referencia tiene una
tabla de juntas (Dip, Dip Direction, propiedad), tres desplegables para elegir la terna, una
estereográfica en vivo con las juntas y el eje del túnel, la importación desde su programa de redes
estereográficas, y un «Combination Analyzer» que calcula todas las ternas y las ordena por presión
necesaria, FS, peso… (análisis de interfaz del programa de referencia, `../Referencias/`, capturas
042, 043; su ayuda, «Joint Orientations», «Multiple Joint Combinations» y «Joint Combination
Analyzer»; Tutoriales 04, 08, 11 y 15). Esta spec fija las juntas del proyecto, su asignación de
propiedades, la elección de la terna y el analizador de combinaciones. Las orientaciones y su
convenio son de OGR-CoreBlock (spec 002), la resistencia de junta y su editor también (specs 005 y
016), la estereográfica es su widget (spec 014) y la importación de juntas, su spec 011.

## Usuarios / actores

- Geólogo que trae las familias medias de un levantamiento o de un programa de redes estereográficas.
- Geotécnico que debe saber qué terna de familias da las cuñas más peligrosas.

## Historias de usuario

- H1: Como geotécnico quiero teclear o importar todas las familias y ver en una estereográfica cuáles
  forman las cuñas.
- H2: Como geotécnico quiero cambiar de terna con un clic o recorrer todas con una flecha.
- H3: Como geotécnico quiero que el programa calcule todas las ternas y me diga cuál es la peor según
  el criterio que elija.
- H4: Como geotécnico quiero dar a cada junta su propiedad (rugosa, lisa) y verla en la tabla.

## Requisitos funcionales (EARS)

**Tabla de juntas**

- **RF-1** (ubicuo): EL SISTEMA tendrá una tabla de juntas con número, nombre opcional, dip, dip
  direction, propiedad y color, con añadir, borrar, subir y bajar filas, pegar desde una hoja de
  cálculo y deshacer.
- **RF-2** (ubicuo): EL SISTEMA dará a un proyecto nuevo tres juntas 45/180, 45/060 y 45/300 con la
  primera propiedad (spec 001, RF-15).
- **RF-3** (ubicuo): EL SISTEMA usará el convenio de orientaciones de OGR-CoreBlock (spec 002) y
  aceptará dip de 0 a 90° y dip direction de 0 a 360°, normalizando 360 a 0.
- **RF-4** (no deseado): SI una orientación está fuera de rango o no es numérica, ENTONCES EL SISTEMA
  la rechazará en la celda con el motivo y no cambiará el modelo.
- **RF-5** (ubicuo): EL SISTEMA numerará las juntas de forma estable (J1, J2…) y usará ese número en
  toda la interfaz, el informe y la API (p. ej. «juntas 1, 3, 5»).
- **RF-6** (ubicuo): EL SISTEMA dará a cada junta un color propio, el mismo en la tabla, la
  estereográfica, la barra de estado, las caras de las cuñas en 3D y el informe.
- **RF-7** (ubicuo): EL SISTEMA asignará a cada junta una propiedad de la lista de propiedades del
  proyecto, definidas con el editor de propiedades de junta de OGR-CoreBlock (specs 005 y 016:
  Mohr-Coulomb, Barton-Bandis, curva potencial, ondulación), más la continuidad (spec 010) y el agua
  (spec 007), que son de este programa.
- **RF-8** (no deseado): SI el usuario borra una propiedad en uso, ENTONCES EL SISTEMA dirá qué
  juntas la usan y les asignará la primera propiedad que quede, con deshacer.

**Estereográfica en vivo**

- **RF-9** (ubicuo): EL SISTEMA mostrará junto a la tabla, en el mismo diálogo, la estereográfica de
  OGR-CoreBlock (spec 014) con las juntas como círculos máximos, cada una con su número y su
  orientación, y el eje del túnel como trazo con un punto en su plunge.
- **RF-10** (evento): CUANDO el usuario edite una celda de orientación, EL SISTEMA redibujará la
  estereográfica del diálogo en menos de 100 ms, antes de aceptar el diálogo.
- **RF-11** (ubicuo): EL SISTEMA mostrará en gris claro las juntas que no forman la terna, con la
  opción de ocultarlas.

**Terna de juntas**

- **RF-12** (ubicuo): EL SISTEMA tendrá tres selectores con las juntas que forman las cuñas
  («J1, J2 y J3» por defecto) y no permitirá elegir la misma junta dos veces.
- **RF-13** (evento): CUANDO haya más de tres juntas, EL SISTEMA mostrará el número de ternas posibles,
  C(n, 3) = n! / (3!·(n − 3)!), y unas flechas que recorran todas las ternas en orden.
- **RF-14** (evento): CUANDO el usuario cambie la terna, EL SISTEMA recalculará las cuñas solo con
  esas tres juntas y las demás no tendrán efecto en el análisis.
- **RF-15** (ubicuo): EL SISTEMA dará a las juntas de la terna, en las cuñas, los papeles «junta 1»,
  «junta 2» y «junta 3» en el orden de los selectores, que son los que usan el código de juntas y
  los modos (spec 005), sin perder su número propio.

**Analizador de combinaciones**

- **RF-16** (estado): MIENTRAS haya más de tres juntas, EL SISTEMA habilitará «Combination
  Analyzer...»/«Analizador de combinaciones...»; con tres o menos, estará deshabilitado con su motivo.
- **RF-17** (evento): CUANDO el usuario pulse «Compute Combinations»/«Calcular combinaciones», EL
  SISTEMA calculará las cuñas de cada terna con el resto del modelo igual (eje, sección, agua,
  sostenimiento, escalado) y listará una fila por terna y cuña.
- **RF-18** (ubicuo): EL SISTEMA mostrará en cada fila la terna, la cuña (nombre y número), su FS, la
  presión necesaria para el FS de diseño, el peso, el volumen y el modo de rotura.
- **RF-19** (ubicuo): EL SISTEMA ordenará la lista por un criterio principal y uno secundario
  («Sort By»/«Ordenar por», «Then By»/«Después por»), entre presión necesaria, FS, peso, volumen y
  altura de vértice, ascendente o descendente.
- **RF-20** (ubicuo): EL SISTEMA filtrará la lista por cuñas: todas, de perímetro, de frente o una
  por su nombre.
- **RF-21** (evento): CUANDO el usuario elija una fila, EL SISTEMA resaltará esa terna en la
  estereográfica del analizador.
- **RF-22** (evento): CUANDO el usuario pulse «Use selected combination»/«Usar la combinación
  elegida», EL SISTEMA pondrá esa terna en el modelo (con deshacer) y recalculará.
- **RF-23** (ubicuo): EL SISTEMA dará un resumen «la más desfavorable» con la terna y la cuña de mayor
  presión necesaria y la de menor FS.
- **RF-24** (ubicuo): EL SISTEMA permitirá copiar la lista y exportarla a CSV y a hoja de cálculo.
- **RF-25** (ubicuo): EL SISTEMA guardará con el proyecto la última lista calculada, marcada como
  desfasada si el modelo cambia después.
- **RF-26** (ubicuo): EL SISTEMA hará el cálculo de todas las ternas en segundo plano con progreso y
  Cancelar (spec 001, RF-27).

**Importación**

- **RF-27** (evento): CUANDO el usuario elija «Import Joints...»/«Importar juntas...», EL SISTEMA
  usará la importación de OGR-CoreBlock (spec 011: familias, planos sueltos, ponderación de Terzaghi,
  sustituir o añadir, duplicados) y añadirá las juntas a la tabla con la primera propiedad.
- **RF-28** (evento): CUANDO el análisis sea probabilístico, EL SISTEMA ofrecerá importar también la
  dispersión de cada familia (Fisher K) para la spec 012.

## Requisitos no funcionales

- Validación: con 5 juntas hay 10 ternas (Tutorial 15 del programa de referencia); el analizador da,
  para cada terna, los mismos resultados que calcular esa terna a mano con la spec 005 (igualdad
  exacta). Con el Tutorial 15 (eje 45/0, cinco juntas) la presión máxima necesaria coincide con la
  del analizador de la referencia a la 3.ª decimal en MPa [NECESITA ACLARACIÓN: falta leer su lista,
  captura 102].
- Rendimiento: el analizador con 10 juntas (120 ternas) sin tensiones in situ termina en menos de 5 s.
- API: tabla de juntas, terna, propiedades y analizador son operaciones de la API (spec 015).
- Idiomas EN/ES.

## UX

Guía de interfaz (`spec/constitution/guia-de-interfaz.md`): B3 (juntas editables también desde el
panel de la estereográfica, spec 011), B4 (mismo color de junta en todas partes: RF-6), B2 (la
estereográfica del diálogo se redibuja al teclear: RF-10), B6 (analizador deshabilitado con su
motivo: RF-16), B8 (validación en la celda: RF-4), B9 (deshacer al borrar).

- [ ] La acción está en un menú y en el buscador de órdenes.
- [ ] Lo deshabilitado dice por qué.
- [ ] Los colores de juntas coinciden con el resto de vistas y se distinguen sin color (número).
- [ ] Cambiar un dato recalcula y redibuja (o muestra progreso y Cancelar).
- [ ] Las entradas numéricas seleccionan al entrar y validan en línea.
- [ ] Se lee entero en español e inglés a 1366×768, en tema claro y oscuro.

## Casos límite

- Dos juntas de la terna paralelas o casi (ángulo entre normales < 1°): no forman cuña; se dice en la
  lista de cuñas «las juntas 1 y 2 son paralelas».
- Dos juntas con el mismo rumbo (intersección paralela al eje o no): cuñas prismáticas (spec 005).
- Junta horizontal (dip 0) o vertical (dip 90).
- Terna con una junta perpendicular al eje del túnel: forma cuñas de frente pero no de perímetro.
- 30 juntas (4060 ternas): el analizador avisa del número antes de calcular.
- Importación sin familias o con una sola.

## Fuera de alcance

- Cuñas formadas por más de tres juntas a la vez (no objetivo de la misión).
- El editor de propiedades de junta y sus criterios (OGR-CoreBlock 005 y 016).
- «Calcular todas las combinaciones» en probabilístico (spec 012).

## Criterios de finalización

- Todos los RF con su test en verde y la suite entera en verde.
- Tutorial 15 cargado con sus cinco juntas: 10 ternas, la peor por presión identificada.
- Demostración manual del diálogo y del analizador en los dos idiomas y los dos temas.

## Dudas abiertas

- [NECESITA ACLARACIÓN: ¿la lista del analizador se guarda con el proyecto (RF-25) o se descarta al
  cerrar el diálogo, como en el programa de referencia?]
- [NECESITA ACLARACIÓN: umbral de «juntas paralelas» (propuesta: 1° entre normales).]
- [NECESITA ACLARACIÓN: colores por defecto de J1, J2, J3 (el programa de referencia usa azul, rojo y
  morado); ¿paleta común con OGR SupraBlock a través de OGR-CoreBlock?]
- [NECESITA ACLARACIÓN: en el analizador, ¿se aplica la misma terna a las cuñas de frente o se
  permite ordenar solo por cuñas de perímetro por defecto?]
