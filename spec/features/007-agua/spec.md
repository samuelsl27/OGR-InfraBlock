# Spec 007 — Agua en las juntas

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

Fase 4 del roadmap de Block (`../../00_ROADMAP.md` desde la carpeta del
repositorio; no se versiona).

| Dependencia | Dónde | Tipo | Hecha cuando |
|---|---|---|---|
| C-006 Equilibrio de bloque rígido | OGR-CoreBlock | **dura** | hecha en OGR-CoreBlock (roadmap «Hecho») **y** la etiqueta de OGR-CoreBlock que fija este repositorio es `v0.1.0` o posterior |
| C-007 Presiones de agua sobre una junta | OGR-CoreBlock | **dura** | hecha en OGR-CoreBlock (roadmap «Hecho») **y** la etiqueta de OGR-CoreBlock que fija este repositorio es `v0.2.0` o posterior |
| I-005 Cuñas de perímetro y de frente | este repositorio | **dura** | `005-cunas-de-perimetro-y-de-frente` está en `spec/completed/` y marcada en el roadmap («Hecho») |

La necesitan (dependencia dura): ninguna todavía.

Última reevaluación: ninguna todavía (se hace con `/sdd-clarify` antes del plan,
y otra vez si cambia alguna dependencia).

## Contexto y objetivo

Las excavaciones subterráneas suelen drenar y el agua en las juntas se toma nula, pero hay casos en
que pesa: gunita sin drenes, cavernas bajo el nivel freático, pozos profundos (Hoek y Brown 1980;
Hoek, Kaiser y Bawden 1995). El programa de referencia da la presión de agua como propiedad de junta
con cuatro tipos: **constante**, **por cota** del nivel freático, **por la superficie del terreno o de
truncamiento** como línea piezométrica (las dos con la opción «presión nula en la excavación») y por
una **malla de presiones** interpolada; en pozo, por la **distancia sobre el frente de techo** o por el
plano del terreno (análisis de interfaz del programa de referencia, `../Referencias/`, captura 045; su
ayuda, «Water Pressure», «Water Pressure Grid», «Interpolation Method»; su manual de teoría, fuerza
de agua; Tutorial 17). Para la presión variable, cada cara de junta se triangula y la fuerza es la
suma por triángulos de γw·profundidad media·área. Esta spec define de dónde sale la presión en cada
punto de una junta de cuña de excavación. Cómo entra la fuerza de agua en el equilibrio es de
OGR-CoreBlock (specs 006 y 007).

## Usuarios / actores

- Geotécnico de cavernas, túneles bajo el freático y pozos.
- Hidrogeólogo que aporta medidas de piezómetros o el resultado de un cálculo de filtración.

## Historias de usuario

- H1: Como geotécnico quiero dar una presión constante en una junta para un tanteo rápido.
- H2: Como geotécnico quiero dar la cota del nivel freático y que la presión crezca con la
  profundidad, con la excavación drenada o no.
- H3: Como hidrogeólogo quiero cargar una malla de presiones medidas o calculadas y elegir cómo se
  interpola.
- H4: Como geotécnico de pozos quiero estudiar cómo cambia el FS con la profundidad de la cuña bajo
  el freático.
- H5: Como revisor quiero ver la fuerza de agua de cada junta de cada cuña.

## Requisitos funcionales (EARS)

**Tipos de presión (propiedad de junta)**

- **RF-1** (ubicuo): EL SISTEMA dará a cada propiedad de junta un tipo de presión de agua: «None»/
  «Sin agua» (por defecto), «Constant»/«Constante», «Elevation»/«Por cota», «Ground/Truncation
  Surface»/«Por superficie» y «Pressure Grid»/«Por malla»; en pozo, además, «Distance above roof
  end»/«Distancia sobre el frente de techo» y «Ground plane»/«Por el plano del terreno».
- **RF-2** (ubicuo): EL SISTEMA aplicará la presión constante uniforme sobre toda la cara de la junta.
- **RF-3** (ubicuo): EL SISTEMA calculará la presión por cota como γw·(zw − y) en cada punto de la
  cara, con zw la cota del freático en coordenadas de la sección e y la cota del punto, y nula por
  encima del freático.
- **RF-4** (ubicuo): EL SISTEMA calculará la presión por superficie igual que por cota, tomando como
  cota del freático en cada X la de la superficie del terreno o de truncamiento (spec 006).
- **RF-5** (opcional): DONDE el usuario marque «Zero pressure at excavation»/«Presión nula en la
  excavación», EL SISTEMA hará la presión nula en el contorno de la excavación y la interpolará hasta
  la hidrostática en el resto de la cara de la junta.
- **RF-6** (ubicuo): EL SISTEMA calculará la fuerza de agua de una cara con presión variable
  triangulando la cara y sumando, por triángulo, la presión en su centroide por su área (exacto para
  presión lineal), en la dirección normal de la junta hacia la cuña.
- **RF-7** (estado): MIENTRAS el eje no sea horizontal y el tipo sea por cota o por superficie, EL
  SISTEMA calculará la cota de cada punto en coordenadas globales y avisará si el plunge supera 5°
  de que la sección no representa la variación de la cota a lo largo del eje.
- **RF-8** (estado): MIENTRAS el modo sea pozo, EL SISTEMA calculará la presión por distancia sobre
  el frente de techo como γw·(d + profundidad del punto bajo el frente de techo), con d la distancia
  del freático sobre ese frente, y por el plano del terreno tomando ese plano (spec 006) como
  freático.
- **RF-9** (ubicuo): EL SISTEMA mostrará la fuerza de agua de cada junta de cada cuña en sus datos
  (spec 005, RF-11).

**Malla de presiones**

- **RF-10** (evento): CUANDO el usuario elija «Pressure Grid...»/«Malla de presiones...», EL SISTEMA
  abrirá una tabla de puntos X, Y, valor, con el tipo de valor (presión de poro, altura piezométrica
  total o altura de presión) y el método de interpolación.
- **RF-11** (ubicuo): EL SISTEMA permitirá teclear, pegar desde una hoja de cálculo, importar y
  exportar la malla como texto separado por comas, tabuladores o espacios (una fila «x y valor»).
- **RF-12** (ubicuo): EL SISTEMA interpolará con uno de estos métodos: placa delgada (Franke, año
  por comprobar: Dudas), placa delgada local con los 10 puntos más próximos, Chugh (Chugh 1981), Chugh modificado (solo
  triángulos que contienen el punto), red irregular de triángulos de Delaunay con interpolación
  lineal, inverso de la distancia (Shepard 1968) y lineal por cota.
- **RF-13** (ubicuo): EL SISTEMA usará como método secundario, donde el elegido no dé valor (fuera de
  la envolvente convexa, o sin puntos en los cuatro cuadrantes), la placa delgada local y, si
  tampoco, el inverso de la distancia, y dirá en el informe cuántos puntos lo necesitaron.
- **RF-14** (ubicuo): EL SISTEMA convertirá alturas en presión con u = γw·(h − y) para la altura
  total y u = γw·hp para la de presión, y tomará nula toda presión negativa.
- **RF-15** (ubicuo): EL SISTEMA dibujará los puntos de la malla en las vistas 2D, con sus valores si
  el usuario lo elige, y permitirá ver en 3D los contornos de presión interpolada sobre las caras de
  las juntas (spec 011).

**Peso específico del agua**

- **RF-16** (ubicuo): EL SISTEMA usará el peso específico del agua de la spec 003 (9.81 kN/m³ por
  defecto) en todos los tipos salvo el constante y el de presión de poro de la malla.

## Requisitos no funcionales

- Validación analítica: en una cara triangular totalmente bajo el freático, con presión por cota, la
  fuerza es γw·(zw − y_c)·A con y_c la cota del centroide (1e-12 relativo), sea cual sea la
  triangulación; con la presión nula en la excavación sobre una cara con un lado en la excavación, el
  resultado coincide con la integral exacta de la presión lineal interpolada.
- Validación de la interpolación: cada método reproduce un campo lineal u = a + b·x + c·y exactamente
  dentro de la envolvente (1e-9), salvo el inverso de la distancia, que solo reproduce los valores en
  los puntos de la malla, y el lineal por cota, que solo reproduce campos que dependen de y; la placa
  delgada se contrasta además con un caso publicado de su fuente [NECESITA ACLARACIÓN: qué caso].
- Validación con la referencia: Tutorial 17 (pozo de 5 m de diámetro y 100 m de profundidad, longitud
  10 m, freático a 0, 10, …, 90 m sobre el frente de techo): fuerzas de agua, FS y presión necesaria
  a una unidad de la última cifra publicada [NECESITA ACLARACIÓN: valores por leer de su fichero].
- Rendimiento: con malla de 1000 puntos y placa delgada local, el recálculo tras una edición sigue por
  debajo de 400 ms.
- API: tipos de presión y malla son datos de la API (spec 015). Idiomas EN/ES.

## UX

Guía de interfaz (`spec/constitution/guia-de-interfaz.md`): B11 (avisar de lo que no está del lado de
la seguridad: el agua puede subir el FS de algunas cuñas al apretarlas contra una junta, Tutorial 17;
se dice en el resultado), B6 (tipos de pozo deshabilitados en túnel con motivo), B8 (tabla
tolerante), B12 (unidades de presión y de altura).

- [ ] La acción está en un menú y en el buscador de órdenes.
- [ ] Lo deshabilitado dice por qué.
- [ ] Cada número lleva su unidad.
- [ ] Cambiar un dato recalcula y redibuja.
- [ ] Las entradas numéricas seleccionan al entrar y validan en línea.
- [ ] Se lee entero en español e inglés a 1366×768, en tema claro y oscuro.

## Casos límite

- Freático por debajo de toda la cuña: fuerza nula.
- Freático que corta una cara: solo la parte sumergida carga.
- Malla con un solo punto o con puntos alineados (Delaunay degenerado): se usa el método secundario.
- Malla con puntos duplicados con valores distintos: se rechaza con el punto.
- Presión de agua que levanta la cuña (modo «se levanta», OGR-CoreBlock 006).
- Agua en la cara de truncamiento: nunca (spec 006, RF-12).

## Fuera de alcance

- Cálculo de filtración (es de OGR FEM2D); presiones transitorias.
- Agua en las cuñas de frente con la malla de la sección, mientras no se decida (Dudas).

## Criterios de finalización

- Todos los RF con su test en verde y la suite entera en verde.
- Casos analíticos de fuerza y de interpolación en verde; Tutorial 17 reproducido.
- Demostración manual de los tipos en túnel y en pozo, en los dos idiomas.

## Dudas abiertas

- [NECESITA ACLARACIÓN: ¿se importa la malla de presiones desde los resultados de filtración de
  OGR FEM2D o de OGR Slip2D (formato de la suite)?]
- [NECESITA ACLARACIÓN: año de Franke para la placa delgada (la ayuda cita «Franke, 1985»; la
  referencia habitual es Franke 1982, Math. Comp.); comprobar antes del plan.]
- [NECESITA ACLARACIÓN: umbral de plunge para el aviso de RF-7 (propuesta 5°).]
- [NECESITA ACLARACIÓN: con «presión nula en la excavación» (RF-5), ¿cómo varía la presión entre la
  excavación y el resto de la cara? La ayuda de la referencia no lo dice; propuesta: lineal con la
  distancia al contorno hasta la hidrostática en el punto más alejado de la cara.]
- [NECESITA ACLARACIÓN: ¿se aplica agua a las cuñas de frente con la malla de la sección, que está en
  el plano de la sección?]
- [NECESITA ACLARACIÓN: ¿el tipo de presión va en la propiedad de junta (como en la referencia) o por
  junta, independiente de su resistencia?]
