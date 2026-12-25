<!-- SPDX-License-Identifier: AGPL-3.0-or-later -->

<div align="center">

<img src="docs/images/ogr-infrablock.svg" alt="Logotipo de OGR InfraBlock" width="96">

# OGR InfraBlock

### parte de la suite **OpenGeoRock**

**Software geotécnico de código abierto, construido a la vista.**

Estabilidad de cuñas de roca en excavaciones subterráneas (túneles de eje
cualquiera y pozos verticales) formadas por tres familias de juntas. En
Python, legible, probado y libre.

[![versión](https://img.shields.io/badge/versi%C3%B3n-0.1.1-blue)](#descargar-e-instalar)
[![plataformas](https://img.shields.io/badge/Windows%20%C2%B7%20macOS%20%C2%B7%20Linux-instaladores-informational)](#descargar-e-instalar)
[![tests](https://img.shields.io/badge/tests-1615%20pasan-brightgreen)](#tests)
[![specs](https://img.shields.io/badge/specs-16%20de%2016%20hechas-blue)](#cómo-se-construye)
[![licencia](https://img.shields.io/badge/licencia-AGPL--3.0--or--later-blue)](LICENSE)
[![python](https://img.shields.io/badge/python-3.11%2B-informational)](#desde-el-código-fuente)

[English](README.md) · **Español**

[opengeorock.org](https://opengeorock.org) ·
[Documentación](https://opengeorock.org/es/docs/infrablock/index.html) ·
[Para qué sirve](#para-qué-sirve-y-para-qué-no) ·
[Dónde es fiable](#dónde-es-fiable-y-dónde-todavía-no) ·
[Qué hace](#qué-hace-ogr-infrablock) ·
[Validación](#validación) ·
[Descargar](#descargar-e-instalar) ·
[Tests](#tests) ·
[Licencia](#licencia)

<img src="docs/images/wedges-3d-es.png" alt="Vista 3D de una rampa en cuatro paneles: planta, perspectiva, alzado y perfil. La cuña de techo en verde, la de solera en rosa y otras menores en hastiales y frentes, con los bulones en azul. El panel lateral lista cada cuña con su factor de seguridad, peso y presión" width="860">

</div>

---

## Por qué existe

Casi todos los programas de los que depende un ingeniero geotécnico son
cerrados, caros y opacos: una caja negra en el centro de decisiones sobre
presas, taludes, túneles y cimentaciones. Cuando una cuña de techo sale con un
factor de seguridad de 1,3, no hay forma de leer *por qué*.

OpenGeoRock rehace esas herramientas a la vista: un núcleo de cálculo en
Python sencillo, una interfaz de escritorio y una batería de tests que
cualquiera puede revisar. Los resultados se pueden comprobar en lugar de
creerlos.

**OGR InfraBlock** es el programa subterráneo de la familia de bloques de roca
de la suite. Tres familias de juntas cortan la roca alrededor de una
excavación en bloques; algunos quedan libres para caer o deslizar hacia ella.
El programa encuentra esas cuñas (Goodman y Shi 1985, teoría de bloques; Hoek
y Brown 1980), calcula su factor de seguridad y la presión de sostenimiento
que necesitan, y permite diseñar, comprobar e informar el sostenimiento. Cada
cálculo se contrasta con un caso publicado, una solución cerrada o un caso de
verificación, nunca con una instantánea de lo que el código imprime hoy.

Cómo se usa está explicado paso a paso en la
[documentación](https://opengeorock.org/es/docs/infrablock/index.html).

---

## Descargar e instalar

Instaladores listos para usar, con todo dentro (no hace falta Python), en
[**Releases**](https://github.com/samuelsl27/OGR-InfraBlock/releases/latest):

| Sistema | Archivo | Cómo se instala |
|---|---|---|
| Windows 10/11 (x64) | `OGR-InfraBlock-0.1.1-windows-x64-setup.exe` | **Recomendado.** Ejecútalo y sigue el asistente. |
| Windows 10/11 (x64) | `OGR-InfraBlock-0.1.1-windows-x64.msi` | El mismo programa, para administradores que lo despliegan en muchos equipos. |
| macOS 14.4+ (Apple Silicon) | `OGR-InfraBlock-0.1.1-macos-arm64.pkg` | El Instalador de macOS; la aplicación queda en Aplicaciones. |
| Debian, Ubuntu (x86_64) | `ogr-infrablock_0.1.1_amd64.deb` | `sudo apt install ./ogr-infrablock_0.1.1_amd64.deb` |
| Fedora, RHEL, openSUSE (x86_64) | `ogr-infrablock-0.1.1-1.x86_64.rpm` | `sudo dnf install ./ogr-infrablock-0.1.1-1.x86_64.rpm` |

El programa queda en el menú con su icono, y los proyectos `.ogrib` se abren con
doble clic. En Windows, el asistente pregunta si se instala para todos los
usuarios o solo para ti; lo segundo no pide permisos de administrador. Usa el
`.exe` o el `.msi`, no los dos.

**Los instaladores no están firmados.** La primera vez, SmartScreen puede decir
«Windows protegió su PC» (elige *Más información* → *Ejecutar de todas formas*) y
macOS puede negarse a abrir el paquete (Ajustes del Sistema → Privacidad y
seguridad → *Abrir igualmente*).

Una versión nueva se instala encima de la anterior. Para desinstalar: en Windows,
*Configuración → Aplicaciones*; en Linux, `apt remove ogr-infrablock` o
`dnf remove ogr-infrablock`; en macOS,
`sudo "/Applications/OGR InfraBlock.app/Contents/Resources/uninstall.sh"`. Tus
proyectos y ajustes se conservan.

El servidor MCP para agentes de IA y la API de Python no van en los instaladores:
se instalan [desde el código fuente](#desde-el-código-fuente). Lee
[dónde es fiable y dónde todavía no](#dónde-es-fiable-y-dónde-todavía-no) antes de
fiarte de un resultado.

---

## Para qué sirve, y para qué no

**Úsalo para**

- encontrar las mayores cuñas que tres familias de juntas pueden liberar
  alrededor de un **túnel, galería, rampa o caverna**, o de un **pozo vertical**,
  y saber cuáles caen o deslizan;
- dimensionar y comprobar el **sostenimiento** que las sujeta: malla de bulones,
  bulones sueltos, gunita, o la presión necesaria para un FS de diseño;
- ver qué hacen en esas cuñas el **agua**, una fuerza **sísmica** o las
  **tensiones in situ**;
- reducir las cuñas a lo que se ve en obra (longitud de traza, persistencia) o
  recortarlas con la **superficie del terreno** u otro plano;
- con más de tres familias de juntas, saber **qué terna** es la crítica;
- elegir la **dirección de un túnel** antes de excavarlo;
- convertir la dispersión de los datos de juntas en una **probabilidad de rotura**
  en cada parte del perímetro;
- contrastar el resultado de otro programa: aquí se puede leer cada paso.

**No lo uses para**

- la rotura del **propio macizo** (fluencia, lajado, zonas plásticas) ni para
  deformaciones: eso pide un cálculo tensional;
- bloques de **más de tres planos de junta**, o varios bloques que se empujan entre
  sí. Cada cuña se calcula sola;
- cuñas que **giran**: solo se consideran la caída, el deslizamiento y el
  levantamiento;
- **flujo de agua** o un cálculo sísmico dinámico. El agua es una presión dada y el
  sismo, una fuerza constante;
- diseñar el sostenimiento por convergencia-confinamiento;
- taludes: eso es OGR SupraBlock.

---

## Dónde es fiable, y dónde todavía no

InfraBlock se ha comparado con **el programa de referencia** (un programa comercial
de cuñas en excavaciones subterráneas, que por regla del proyecto no se nombra) en
una evaluación terminada el **2026-12-24**. Abarca 24 casos (los siete ejemplos y
los diecisiete tutoriales que trae ese programa), 40 pasos intermedios de los
tutoriales y 70 modelos nuevos hechos para ello.

**En resumen:** la geometría de las cuñas, su peso y su factor de seguridad son
fiables en las situaciones de abajo. Hay que tener cuidado con los **bulones que
nacen justo en una esquina**, los **pozos con agua**, la **presión necesaria en
hastiales verticales** y los **cálculos probabilísticos largos**.

### Cuánto coincide

Un *campo* es un número de una cuña: un volumen, un factor de seguridad, una
fuerza. Dos valores *coinciden* cuando difieren menos del 0,1 %.

| Grupo | Campos comparados | Coinciden | De dónde sale el resto |
|---|---:|---:|---|
| Ejemplos y tutoriales instalados | 8508 | 97,1 % | Un límite de traza de 3 m que la referencia rebasa (3,010 m); las tensiones in situ, donde la referencia no cuenta el peso de la cuña; la posición de cuñas que caben en varios sitios |
| Pasos intermedios de los tutoriales (40) | 5766 | 93,7 % | Los mismos límites de traza y las tensiones in situ |
| Geometría (24 modelos nuevos) | 203 031 | 98,6 % | El ángulo del vértice en túneles ascendentes; cuñas de frente algo mayores aquí |
| Sostenimiento (18 modelos nuevos) | 27 384 | 97,8 % | Bulones que nacen en una esquina (**defecto de aquí**, abajo); secciones con entrantes |
| Agua y sismo (16 modelos nuevos) | 49 455 | 94,8 % | Juntas a medio sumergir, donde la referencia sobrestima la fuerza del agua |
| Pozo vertical (12 modelos nuevos) | 29 934 | 82,8 % | La profundidad a la que se pone cada cuña (**defecto de aquí**, abajo) |

En los cuatro grupos de modelos nuevos no hay ninguna cuña que aparezca en un
programa y no en el otro. No toda diferencia es un defecto de InfraBlock: se ha
mirado cada una, y las que no se han podido explicar están más abajo.

**Probabilístico.** Media de la mayor presión de sostenimiento de cada muestra, en
MPa. La referencia tiene dos cálculos, su motor probabilístico y su tabla de lotes,
que calcula cada muestra por separado, y no siempre coinciden entre sí.

| Tutorial | Muestras (referencia / aquí) | Referencia, motor | Referencia, tabla | InfraBlock | Tiempo aquí |
|---|---:|---:|---:|---:|---:|
| Orientación de las juntas | 1000 / 1000 | 0,01137 | 0,01133 | 0,01134 | 9 s |
| Familias importadas, persistencia limitada | 1000 / 1000 | 0,03923 | 0,03125 | 0,03121 | 518 s |
| Con bulones | 10 000 / 2000 | 0,00623 | 0,00508 | 0,00767 | 421 s |
| Varias ternas | 4000 / 4000 | 0,01775 | 0,01769 | 0,01737 | 383 s |

- Tres de los cuatro coinciden con la tabla dentro del azar.
- Con bulones, InfraBlock da un **23 % más** que el motor y un 51 % más que la
  tabla. Casi todo es a propósito: busca la peor posición de la cuña entre los
  bulones. Cerca de un 1,7 % viene del defecto en hastiales verticales, abajo.
- Con los mismos datos de entrada en cada muestra, los FS de perímetro coinciden en
  2638 de 2638 cuñas en un tutorial y en 2998 de 2998 en otro.

### Un ejemplo publicado que se puede repetir

Las capturas de esta página son la rampa del capítulo *Structurally controlled
stability in tunnels* de *Practical Rock Engineering*, de Hoek: sección de
7 × 6,7 m, eje con 15° de inmersión hacia el sur, juntas 70/036, 85/144 y 55/262
(buzamiento/dirección), rozamiento de 30° y sin cohesión.

| Cuña | Peso, t: publicado | Aquí | FS: publicado | Aquí | FS con tensiones in situ: publicado | Aquí |
|---|---:|---:|---:|---:|---:|---:|
| Techo | 44,2 | 44,2 | 0 | 0 | 1,23 | 1,23 |
| Hastial derecho | 5,2 | 5,2 | 0,36 | 0,36 | 0,70 | 0,69 |
| Hastial izquierdo | 3,6 (3,3 en su figura) | 3,3 | 0,40 | 0,40 | 0,68 | 0,68 |
| Solera | 182 | 181,9 | estable | estable | no lo da | estable |

El capítulo no da el peso específico de la roca; aquí se usan 2,7 t/m³. Con bulones
de 3 m y 10 t a 1,5 × 1,5 m publica FS 1,40, 3,77 y 4,77 en techo, hastial derecho y
hastial izquierdo. InfraBlock da 1,27, 3,86 y 4,77 con la malla de las capturas,
pero el capítulo no dice dónde empiezan sus bulones, así que esto no comprueba el
sostenimiento.

### Defectos conocidos, y qué hacer mientras tanto

| Qué pasa | Efecto | Qué hacer |
|---|---|---|
| **Los bulones que nacen justo en una esquina** de la sección pueden no contarse | El FS sale mal: 1,105 en lugar de 1,210 en un caso. En los casos vistos queda del lado de la seguridad | Empezar la malla a unos centímetros de la esquina y comprobar que el FS no da un salto |
| **Pozo con nivel freático:** las cuñas se colocan por su vértice, y una larga puede quedar fuera del pozo | Presión de agua y FS equivocados, por debajo o por encima: 0,48 en lugar de 1,58 en una cuña, y «estable» en lugar de 15,9 en otra | No usar el nivel freático con cuñas largas en comparación con el pozo. Dar una presión constante, calculada a mano para la profundidad de la cuña |
| **La presión de sostenimiento necesaria en caras verticales o casi** puede salir muy exagerada por un redondeo | Hasta 17 veces de más. Nunca pide de menos y no cambia el FS. En un probabilístico, unas pocas muestras pueden dominar el máximo: 0,230 MPa donde la referencia no pasa de 0,014 | Aplicar una presión menor y leer el FS que da. En la vista de probabilidad, mirar también un percentil menor que 100 |
| **Los diálogos de estadística de bulones, gunita y tensiones in situ solo se abren una vez** por ventana. Después no se abre ninguno de los tres, y no hay aviso | No se pueden terminar de definir las distribuciones | Guardar, cerrar la ventana del proyecto y volver a abrirla para cada diálogo, o usar `probabilistic_set` desde Python |
| **El probabilístico con persistencia variable es lento** | 1000 muestras tardaron unos 9 minutos en un tutorial. La referencia tarda segundos | Probar antes con 100 o 200 muestras y dejar el cálculo completo para el final. «Cancelar» funciona |

**Diferencias aún sin explicar**

- Una cuña de hastial con bulones, en una sección en T: FS 4,478 en un programa y
  4,829 en el otro.
- Dos cuñas en pozos con agua que no siguen la regla hallada para las demás.
- Tres modelos en los que los bulones levantan la cuña: los dos programas dan modos
  de rotura distintos, caída y deslizamiento, y no se ha comprobado cuál acierta.

**Lo que aún no hay:** una plantilla de proyecto para la intersección de galerías,
un eje ascendente (la inmersión va de 0° a 90°; hay que girar la dirección 180° y
dibujar la sección reflejada), escalar, girar o reflejar la sección, elegir los ejes
y la leyenda de las gráficas, gráficas con todas las cuñas de varios tramos, repetir
un cálculo con semilla aleatoria, y las muestras de cada caso en los resultados por
lotes y de hoja de cálculo. En el analizador de combinaciones, ordenar por factor de
seguridad deja la peor cuña **la última** hasta que se cambia el orden a ascendente.

### Arreglado el 2026-12-24

- **La ventana se bloqueaba** en los cálculos probabilísticos largos. Ahora sigue
  respondiendo.
- **La K de Fisher cambiaba sola** al aceptar *Datos de entrada* (de 78 a 1,08 en un
  caso). **Revisa la K de cada familia en los proyectos probabilistas guardados
  antes de esta fecha**: el fichero puede llevar un valor malo. Compárala con tus
  datos originales, corrígela y vuelve a calcular.
- **El servidor MCP se bloqueaba o se cerraba** a veces tras muchos cálculos largos,
  por los hilos de una biblioteca que usa. Con el arreglo, 10 de 10 pruebas de 110
  cálculos seguidos terminaron bien; antes se bloqueaban 3 de cada 10.

### Límites de la evaluación

- Compara dos programas. Que coincidan no demuestra que los dos acierten; las
  [referencias externas](#validación) de más abajo cubren una parte de eso.
- El programa de referencia se manejó con órdenes, no se siguió a mano paso a paso.
- Parte de los casos se siguió en la ventana real sin mostrarla, con ratón y teclado
  simulados, así que la comodidad de uso solo se ha juzgado en parte.
- El tutorial con bulones se calculó con 2000 de sus 10 000 muestras, y algunos casos
  con menos.
- Tres de los cinco barridos automáticos de las órdenes de la ventana se cortaron por
  tiempo.
- Seis modelos nuevos de sostenimiento con el eje ascendente no se compararon.
- En el tutorial de familias importadas, la comparación muestra a muestra lleva 84
  muestras. Los 584 FS coinciden, pero la mitad de los volúmenes y un tercio de las
  presiones no (hasta un 10 % en la presión). La persistencia de cada muestra tuvo
  que estimarse, así que esto no dice qué programa acierta.

Como dice la licencia, **no hay garantía**. Contrasta los
resultados con un cálculo independiente antes de basar un diseño en ellos. Un
proyecto lo firma una persona, no un programa.

---

## Qué hace OGR InfraBlock

### La excavación

- **Sección** dibujada con el ratón, escrita en una tabla de coordenadas,
  creada desde una plantilla (circular, herradura, en D) o importada de
  **DXF**; vértices que se añaden, mueven y borran con rejilla, enganches y
  línea de órdenes; la sección se comprueba, se limpia, se simplifica y se
  exporta de nuevo a DXF.
- **Calcar**: una imagen puesta a escala, y girada, por dos puntos conocidos, y
  las polilíneas de un DXF como guías a las que se enganchan los puntos.
- **Eje** de cualquier trend y plunge, siempre a mano en el panel lateral, o
  **pozo vertical**; túnel de longitud infinita o **finita**.
- **Superficie del terreno** y **superficies de truncamiento** que recortan las
  cuñas de perímetro, **planos de truncamiento de frente** que recortan las de
  frente y **plano del terreno sobre un pozo**.
- Pesos específicos de roca y agua, **fuerza sísmica pseudoestática** dada de
  varias formas, **tamaño mínimo de cuña**, **FS de diseño** y coeficientes
  parciales del **Eurocódigo 7** (DA1-C1, DA1-C2, DA2, DA3) o una norma de
  diseño del usuario.

### Juntas

- Tabla de familias (buzamiento, dirección de buzamiento, propiedad) con una
  **estereográfica** en vivo de las juntas y el eje del túnel.
- **Propiedades de junta**: resistencia de Mohr-Coulomb, Barton-Bandis y curva
  potencial, ondulación, continuidad (infinita, persistencia o longitud de
  traza) y agua.
- Con más de tres familias, la terna se elige con un contador que las recorre
  todas, y el **analizador de combinaciones** calcula cada terna y las ordena.
- **Importación** de familias o planos sueltos desde los datos de un programa
  de redes estereográficas o una tabla CSV, con la estadística de Fisher de
  cada familia.
- **Importación de propiedades**: las de junta, bulón y gunita de otro
  proyecto, con sus distribuciones.

<img src="docs/images/input-data-es.png" alt="Diálogo de datos de entrada, pestaña de orientación de las juntas: una tabla con las juntas 70/36, 85/144 y 55/262 y su propiedad, la combinación de juntas debajo y la estereográfica a la derecha" width="820">

*Las juntas del ejemplo en «Datos de entrada».*

<img src="docs/images/combinations-es.png" alt="Analizador de combinaciones: una tabla de cuñas ordenadas por presión necesaria, con las juntas, el factor de seguridad, el peso, el volumen y la altura del vértice de cada una, y la estereográfica de la terna elegida" width="820">

*El analizador de combinaciones. El ejemplo publicado tiene tres familias; aquí se ha añadido una cuarta, 30/090, solo para enseñarlo.*

### Cuñas

- La **cuña máxima** de cada código de juntas (000–111): hasta seis **cuñas de
  perímetro** y una en cada **frente** del túnel, con el nombre de su posición
  (techo, solera, hastiales superiores e inferiores, frente cercano y lejano).
- De cada cuña: **factor de seguridad**, **modo** de rotura (caída,
  deslizamiento sobre una junta o sobre la intersección de dos, estable sin
  condiciones), dirección de deslizamiento, volumen, peso, altura y ángulo del
  vértice, área expuesta, área, persistencia y traza de cada cara de junta,
  fuerzas normal, de agua y de corte y la **presión de sostenimiento
  necesaria** para el FS de diseño.
- **Escalado** de las cuñas a lo que se ve en obra (longitud de traza o
  persistencia de cada junta, volumen, peso, área expuesta, altura de vértice,
  longitud a lo largo del eje), para todas o para una; **filtros** de modos de
  rotura y de códigos de juntas.

<img src="docs/images/wedges-multi-es.png" alt="Seis paneles, uno por cuña, cada uno con el túnel, la cuña y, debajo, su peso, la presión de sostenimiento necesaria y el modo de rotura; el factor de seguridad va en el título de cada panel" width="820">

*Un panel por cuña. Con los bulones, la cuña de techo pasa de FS 0 a 1,27.*

### Agua y tensiones in situ

- **Presión de agua** en las juntas: constante, por la cota de un nivel
  freático, por la superficie del terreno o de truncamiento como línea
  piezométrica, o por una **malla de presiones** interpolada con siete métodos
  (spline de placa delgada, spline de placa delgada local, Chugh, Chugh
  modificado, Delaunay, inverso de la distancia, lineal por cota); en pozo,
  por la profundidad del freático sobre el frente de techo; presión nula en el
  contorno de la excavación como opción.
- **Tensiones in situ**: campo constante o gravitacional, no necesariamente
  alineado con el eje, resuelto alrededor de la sección por **elementos de
  contorno 2D en deformación plana completa** (cortante en el plano y
  antiplano; Crouch y Starfield 1983, Brady y Bray 1978) y muestreado en los
  triángulos de cada cara de junta. La fuerza normal se suma a la activa y el
  FS es el mayor del calculado con y sin tensiones, porque una cuña que se
  mueve pierde ese apriete (Hoek y Brown 1980).

<img src="docs/images/field-stress-es.png" alt="Diálogo de tensiones in situ: campo constante con tensiones principales de 30, 21 y 15 t/m² y sus direcciones, el campo gravitacional desactivado y las opciones avanzadas" width="380">

*El campo de tensiones del ejemplo publicado. Con él, la cuña de techo pasa de FS 0 a 1,23.*

### Sostenimiento

- Dos **diseñadores**: el de perímetro (la sección con el contorno de cada
  cuña) y el de frentes (el frente con sus cuñas).
- **Mallas de bulones** entre dos puntos del contorno (normales a él, por trend
  y plunge locales, por ángulo o radiales desde un punto de perforación;
  separación en el plano y fuera de él, desfase), **bulones sueltos** que se
  mueven con asas en 3D, **capas de gunita** y **presiones de sostenimiento**,
  en el perímetro y en los frentes.
- **Siete tipos de bulón**: fuerza simple, anclaje mecánico, barra adherida,
  cable, split set, swellex y definido por el usuario, con su capacidad donde
  cruzan cada cuña, eficiencia por coseno y cortante opcional.
- La altura máxima de vértice como guía de la longitud de bulón, y la
  información de cada bulón (dónde cruza, cuánto carga).

<img src="docs/images/support-perimeter-es.png" alt="Sección de la rampa sobre una rejilla con el contorno de las cuñas de techo, hastiales y solera, y los bulones en azul alrededor de los hastiales y la bóveda" width="820">

*El diseñador de sostenimiento de perímetro. El panel lateral da el FS de cada cuña con y sin sostenimiento.*

### Vistas

Sección, **estereográfica**, **3D en cuatro paneles** (planta, perspectiva,
alzado y perfil), una perspectiva **por cuña**, las cuñas de frente, los dos
diseñadores de sostenimiento, el gráfico del eje del túnel, la vista de
probabilidad y el informe, en un solo selector. Visibilidad de cuñas y de
bulones, un deslizador que saca las cuñas de la roca, animación, **medida** de
longitudes y ángulos en 3D, **contornos** sobre las caras de junta y
herramientas de anotación.

<img src="docs/images/stereonet-es.png" alt="Estereográfica con los círculos máximos y los polos de las juntas 70/036, 85/144 y 55/262 y el eje del túnel en 180/15, junto a la tabla donde se editan" width="820">

*Las tres familias de juntas del ejemplo y el eje de la rampa.*

### Análisis probabilístico

Orientaciones de las juntas (Fisher o por buzamiento y dirección), su
resistencia, su continuidad y la capacidad del sostenimiento como **variables
aleatorias**; muestreo por hipercubo latino o Monte Carlo con semilla fija o
aleatoria y correlación de los parámetros de resistencia. Resultados **por
tramo del perímetro** a un percentil elegido (presión de sostenimiento,
profundidad y peso máximos, FS mínimo, **probabilidad de rotura**), dibujados
como barras normales al contorno; probabilidad de rotura de las cuñas de
frente, cuñas medias, histogramas, acumuladas y gráficos de dispersión con
ajuste de distribución, exportación de los datos y un modelo determinista
creado desde una muestra elegida.

<img src="docs/images/probability-view-es.png" alt="Vista de probabilidad: barras normales al contorno de la sección con la presión de sostenimiento máxima de cada tramo, más largas en la bóveda; arriba, la probabilidad de rotura del frente cercano, 0,990, y del lejano, 0,590" width="820">

*Presión de sostenimiento máxima de cada tramo con 400 muestras. La dispersión de las juntas toma los intervalos ± del ejemplo publicado como desviaciones típicas, que es nuestra interpretación. Son pocas muestras: enseña la vista, no es un resultado para usar.*

<img src="docs/images/histogram-es.png" alt="Histograma del peso de las cuñas en un tramo de la clave: la mayoría pesa menos de 60 t, con una cola hasta 262 t; media, 28,8 t" width="820">

*Peso de las cuñas que alcanzan un tramo de la clave en el mismo cálculo.*

### Orientación del túnel

Un barrido del eje en trend y plunge para la terna actual o para todas, que
lista las orientaciones que dan el valor crítico de un dato (número de cuñas
por modo, FS mínimo, volumen, peso, área, presión máxima para el FS de
diseño), y el **gráfico del eje del túnel**: ese dato frente a trend y plunge
como contornos, barras 3D o curva, con el eje actual marcado y arrastrable y
**datos de usuario** definidos como expresiones.

<img src="docs/images/tunnel-axis-plot-es.png" alt="Contornos de color de la presión de sostenimiento frente a la dirección (0 a 360°) y la inmersión (0 a 45°) del eje, con líneas discontinuas en el eje actual, 180° y 15°" width="820">

*370 orientaciones de la rampa, con sus bulones puestos: la presión necesaria para FS 1,5 va de 0,03 a 7,65 t/m² según la dirección.*

### Informe y exportación

Un **informe** en el idioma del programa y las unidades del proyecto: resumen
del proyecto, datos generales, sismo, escalado, juntas y propiedades,
bulones, gunita, sostenimiento de perímetro y de frentes y la tabla de cuñas
con los campos elegidos, más vistas como imágenes. Se guarda como HTML
autocontenido, **PDF** o texto, se imprime, se copia o se abre en el
navegador. Además: la tabla de cuñas a CSV, el proyecto entero como libro de
hoja de cálculo (`.xlsx`), la geometría 3D (excavación, superficies, cuñas,
bulones) a **DXF 3D** en coordenadas locales o globales, y un fichero JSON de
intercambio con los otros programas de la suite.

<img src="docs/images/report-es.png" alt="Informe con el resumen del proyecto, el menor factor de seguridad, la mayor presión necesaria y los datos generales, con los botones del informe en el panel lateral" width="820">

*El informe, dentro de la ventana.*

### Y además

Interfaz en **español e inglés**, temas claro y oscuro, **deshacer y rehacer**
con un historial por el que saltar, un buscador de órdenes que llega a toda
acción, seis sistemas de unidades (métrico con MPa, kPa o toneladas; imperial
con tons, ksf o psf), un fichero de proyecto `.ogrib` en JSON puro que guarda
los resultados, y todas las versiones anteriores del formato siguen abriendo.

### Desde Python, desde un agente de IA, por lotes

Cada operación de la ventana es una operación de una **API de Python sin
ventana** (107 operaciones, valores en kN, kPa, m, kN/m³ y grados):

```python
from ogr_infrablock.client import Api

api = Api(language="es")                         # o "en"
p = api.project_new()["project_id"]              # el proyecto por defecto
api.section_template(p, kind="horseshoe")
api.excavation_set(p, trend=30.0, plunge=0.0)
api.joints_set(p, joints=[
    {"dip": 60.0, "dip_direction": 30.0, "property": "p1"},
    {"dip": 60.0, "dip_direction": 150.0, "property": "p1"},
    {"dip": 55.0, "dip_direction": 270.0, "property": "p1"},
])
for w in api.wedges_get(p)["wedges"]["wedges"]:
    print(f'{w["name"]:>12} [{w["number"]}]  FS {w["fs"]:7.3f}  {w["weight"]:8.1f} kN  {w["mode"]}')
api.project_save(p, path="tunel.ogrib")
print(api.help("automation_run"))                # cada operación se documenta sola
```

```text
       Floor [1]  FS     inf     931.6 kN  stable
  Lower Left [2]  FS  44.611       6.6 kN  sliding_two
 Lower Right [3]  FS  59.918       3.3 kN  sliding_two
  Upper Left [6]  FS  13.156       5.1 kN  sliding_one
 Upper Right [7]  FS  12.627       7.7 kN  sliding_one
        Roof [8]  FS   0.000     131.0 kN  falling
    Near End [9]  FS   4.378     711.0 kN  sliding_one
     Far End [10]  FS   7.195     489.0 kN  sliding_two
```

El **servidor MCP** (extra `[mcp]`) da a un agente de IA una herramienta por
operación, por stdio. Si la ventana del programa está abierta, el agente
trabaja en *sus* proyectos: el usuario ve cada cambio y puede deshacerlo. El
agente lee ficheros de cualquier carpeta, pero solo los escribe dentro de la
carpeta de trabajo (`--workdir`); un lote y una automatización escriben junto a
sus proyectos y su hoja, así que estos también van dentro. Un «cancelar» del
agente nunca para un cálculo que lanzó el usuario, y sus llamadas esperan
mientras el usuario calcula.

```bash
ogr-infrablock-mcp --workdir C:\ruta\a\proyectos --language es
# --no-window: nunca actuar sobre una ventana abierta;  --log-file: registro a un fichero
```

**Archivo → Cálculo por lotes...** calcula una cola de proyectos y escribe un
libro de resultados por cada uno. **Análisis → Automatizar desde hoja de
cálculo...** calcula un caso por fila de una hoja: el usuario elige qué datos
varían por columna (cualquier ruta del modelo) y obtiene los resultados,
opcionalmente cada caso guardado como proyecto y un registro de errores por
celda. Las mismas operaciones están en la API (`batch_run`,
`automation_template`, `automation_run`).

---

## Validación

### Cada cálculo contra una referencia externa

Los tests contrastan los números con **casos publicados, soluciones cerradas
e identidades**, nunca con una instantánea de la salida del propio programa:
una instantánea congela el error que haya. La referencia de comportamiento es
un programa comercial de cuñas en excavaciones subterráneas cuyos tutoriales y
manual de teoría se leen pero no se publican ni se nombran (regla del
proyecto); sus números están transcritos en los tests con su fuente.

| Qué | Referencia | Resultado |
|---|---|---|
| Cuñas de perímetro y de frente: geometría, fuerzas, FS, modo, presión | tutorial de inicio rápido del programa de referencia, todos los campos de todas las cuñas | cuñas 1, 3, 6, 8 a 1e-9; 9 y 10 a 1e-4 (en esa sección y con esas juntas) |
| Diez ternas de juntas con cuñas de frente | un segundo tutorial del programa de referencia | todas dentro de tolerancia |
| Cuñas de frente en secciones con entrantes | dos túneles que se cruzan y las veinte cuñas de frente del tutorial de orientaciones del túnel (solera escalonada) | área, volumen y altura de vértice iguales o mayores que los de la referencia y a 1e-3 (la referencia se queda hasta 3e-4 por debajo del triángulo exacto); FS a 1e-3 |
| Mayor triángulo de la cuña de frente | enumeración exhaustiva de todos los contactos, secciones con entrantes al azar | 1e-6 |
| Sólidos de las cuñas | ejemplos del manual de teoría (§7, §9), techo plano, simetrías | analíticos |
| Truncamiento por superficies y planos | dos tutoriales (pesos 4,082, 3,341, 2,157, 0,719, 0,538 MN) | a media unidad de la última cifra publicada |
| Cono truncado por un plano | 1 − (1 − d/h)³ | 1e-12 |
| Fuerza de agua en una cara de junta | integral cerrada γw·A·(a/3 − h/6) | 1,3e-5 |
| Agua: pozo con nivel freático | un tutorial, todos los números de sus tres pantallas de resultados | a media unidad de la última cifra |
| Interpolación de la malla de presiones | campo lineal en seis métodos; spline de placa delgada | 1e-9; 1e-12 |
| Tensiones por elementos de contorno | Kirsch (1898), hueco circular, con cortante en el plano y antiplano | < 2 % desde 1,01 radios (0,5 % con 200 elementos); contorno sin tracción a 1e-9 |
| FS con tensiones in situ | manual de teoría §9 (σn = 150, FS 0,46); un tutorial: 1,337, 0,729, 0,746, 1,166 | 1e-9; tutorial a 0,005 (su tabla dice 1,165) |
| Bulones y gunita | manual de teoría §7 (FS 0,933); los doce FS de un tutorial de sostenimiento; las fuerzas de un bulón | como lo publicado |
| Escalado | homotecia ×0,5, ×0,25, ×0,125; un tutorial de escalado en cuatro pasos | 1e-12; pesos y FS a menos del 1 % |
| Probabilístico | un tutorial con 1000 muestras: tramo 9, media 11,339 kPa frente a 11,29 | 0,4 errores típicos (desviación típica +7,2 %) |
| Orientación del túnel | un tutorial: presión máxima de diez ternas; sus 14 filas de FS mínimo | a menos de 0,0005 MPa; las mismas 14 filas |
| Informe, CSV y DXF 3D | el texto de la referencia en cada celda; sus volúmenes por lotes | iguales; volúmenes a 1e-9 |
| API, ventana, MCP y lotes | el mismo proyecto calculado por los cuatro caminos | idénticos |
| Automatización | un tutorial rehecho desde una hoja (freático de 0 a 90 m) | fuerzas de agua a media unidad del tercer decimal |
| Formato de proyecto | un fichero de muestra de cada una de las 18 versiones del formato | todos abren |

Los tests que leen los ficheros de ejemplo del propio programa de referencia
se saltan, diciendo por qué, donde esos ficheros privados no están; los
números transcritos en `tests/_reference.py` se ejecutan en cualquier sitio.

## Desde el código fuente

Python **3.11 o posterior** y **git**. El núcleo compartido `ogr-coreblock` se
instala desde su repositorio de GitHub en la etiqueta que fija
`pyproject.toml` (hoy la `v0.1.27`). Los repositorios son públicos: no hace falta
ninguna cuenta.

```bash
git clone https://github.com/samuelsl27/OGR-InfraBlock.git
cd OGR-InfraBlock
python -m venv .venv
.venv/bin/python -m pip install -e ".[mcp]"        # Windows: .venv\Scripts\python
.venv/bin/python -m ogr_infrablock                 # la ventana (opcional: proyecto.ogrib …)
.venv/bin/ogr-infrablock-mcp                       # el servidor MCP
```

Lo que trae: **OGR CoreBlock** (`ogr-coreblock`, el núcleo compartido con el
programa de taludes rocosos: geometría de bloques, cinemática, resistencia de
juntas, factor de seguridad, bulones, estereográfica, estadística, el widget
3D de bloques), **OGR GUI** (`ogr-gui`, la apariencia común de la suite),
PySide6, VTK (pyvista), NumPy, SciPy y matplotlib. No depende de `ogr-core`.

---

## Tests

```bash
QT_QPA_PLATFORM=offscreen python tests/_runner.py
```

En PowerShell: `$env:QT_QPA_PLATFORM='offscreen'; .venv\Scripts\python tests\_runner.py`.

- El proyecto usa **su propio runner** (`ogr_coreblock.testing.runner` de OGR
  CoreBlock, preparado por `tests/_runner.py`): **no hace falta pytest**. Los
  ficheros son `tests/test_<area>.py` con funciones `test_*` sin argumentos.
- `QT_QPA_PLATFORM=offscreen` hace falta porque los tests de la interfaz crean
  ventanas Qt reales, vistas 3D incluidas, que nunca llegan a la pantalla.
- Corre en paralelo por defecto (la mitad de los procesadores lógicos), en
  serie cada 100 commits (`--serial`, `--parallel`, `-j N`); los tests de
  tiempos (`TIMED`) van al final, solos.
- Cada corrida empieza con `tree:` y `shared:` y **se niega** (código 2) si el
  núcleo instalado no es la versión que fija `pyproject.toml`. `--dev-core`,
  con `PYTHONPATH` apuntando a un árbol de OGR-CoreBlock, prueba un cambio del
  núcleo aún sin etiqueta; dice `DEV CORE` y nunca vale como evidencia de una
  versión.
- Los 21 tests de tiempos comparan tiempo real con límites fijados en el PC de
  desarrollo; con la máquina muy cargada, los más justos pueden fallar.
- Las preferencias van a una carpeta de la corrida (`OGR_SETTINGS_DIR`) y cada
  test deja como estaba lo que cambia: idioma, tema, ajustes, semillas,
  cachés.

Además de los números, la batería hace cumplir las reglas del proyecto: todo
texto visible pasa por `tr()` con su entrada en español (y no sobra ninguna
clave), toda acción es alcanzable desde un menú y desde el buscador de
órdenes, todo fichero Python lleva su cabecera de licencia SPDX y ningún
fichero versionado nombra al programa de referencia ni a su empresa.

**Última corrida completa (2026-12-25): pasan los 1615 tests.** Cuatro de ellos
necesitan ficheros que no se publican; en una copia sin ellos se saltan. Los tests
están en 187 ficheros, unas 38 000 líneas para unas 54 000 de programa. Esa corrida,
en paralelo, tardó unos 5 minutos en el PC de desarrollo; en serie son unos 17.

---

## Estructura

| Ruta | Contenido |
|---|---|
| `ogr_infrablock/core/section/` | Sección de la excavación y superficies (specs 002, 006) |
| `ogr_infrablock/core/excavation/` | Eje, longitud, túnel o pozo, sismo, norma de diseño (spec 003) |
| `ogr_infrablock/core/joints/` | Juntas, propiedades, combinaciones, importación (spec 004) |
| `ogr_infrablock/core/wedges/` | Cuñas de perímetro y de frente, escalado y filtros (specs 005, 010) |
| `ogr_infrablock/core/water/` | Presión de agua y su malla (spec 007) |
| `ogr_infrablock/core/stress/` | Tensiones in situ por elementos de contorno 2D (spec 008) |
| `ogr_infrablock/core/support/` | Bulones, gunita y presiones (spec 009) |
| `ogr_infrablock/core/views/` | El modelo de las vistas y las anotaciones (spec 011) |
| `ogr_infrablock/core/probabilistic/` | Muestreo y resultados por tramo (spec 012) |
| `ogr_infrablock/core/orientation/` | Barrido del eje, datos y expresiones de usuario (spec 013) |
| `ogr_infrablock/core/report/` | Resumen del proyecto, ajustes del informe, escritor `.xlsx` (spec 014) |
| `ogr_infrablock/core/automation/` | Variables de la automatización desde hoja de cálculo (spec 015) |
| `ogr_infrablock/core/project/` | Modelo de proyecto, fichero `.ogrib`, deshacer, anfitrión de los análisis (spec 001) |
| `ogr_infrablock/api/` | Operaciones con nombre sin ventana, su catálogo, lotes y automatización, y el programa tal como lo ve la automatización de OGR-CoreBlock (spec 015) |
| `ogr_infrablock/client.py` | La API desde Python con los mensajes traducidos |
| `ogr_infrablock/mcp_server/` | Servidor MCP (el de OGR-CoreBlock): una herramienta por operación, su guía y sus herramientas propias |
| `ogr_infrablock/gui/` | Ventana PySide6, diálogos y vistas; `actions.py` es la tabla de toda acción y menú |
| `ogr_infrablock/i18n/` | Diccionarios en español y el traductor, sin Qt |
| `packaging/` | Instaladores: PyInstaller, Inno Setup, WiX, `.pkg` de macOS, `.deb` y `.rpm` (spec 016) |
| `tests/` | Un fichero por área, ayudas, una muestra de cada versión del formato de proyecto |
| `spec/` | Constitución y specs; las terminadas, en `spec/completed/` |

Las capas van en un solo sentido: `core → api → {gui, mcp_server, client}`; el
núcleo no importa Qt ni VTK. Lo que es igual en un talud y en un túnel no se
escribe aquí: es de OGR CoreBlock.

---

## Cómo se construye

Desarrollo guiado por especificaciones
([hello-sdd](https://github.com/mouredev/hello-sdd)), como el resto de la
suite: cada funcionalidad es una spec escrita con requisitos en forma EARS, un
plan, tareas pequeñas con los tests primero y un informe de validación que
lleva cada requisito a su test. Cada fase espera la aprobación de la
propietaria.

| Spec | Qué | Hecha |
|---|---|---|
| 001 | Ventana, proyecto `.ogrib` y esqueleto | 2026-12-08 |
| 002 | Sección de la excavación | 2026-12-08 |
| 003 | Eje y modo de análisis | 2026-12-08 |
| 004 | Juntas y combinaciones | 2026-12-08 |
| 005 | Cuñas de perímetro y de frente | 2026-12-08 |
| 006 | Superficies del terreno y truncamiento | 2026-12-08 |
| 007 | Agua | 2026-12-08 |
| 008 | Tensiones in situ | 2026-12-09 |
| 009 | Sostenimiento de perímetro y frentes | 2026-12-09 |
| 010 | Escalado y filtros | 2026-12-09 |
| 011 | Vistas | 2026-12-11 |
| 012 | Análisis probabilístico | 2026-12-11 |
| 013 | Orientación del túnel | 2026-12-11 |
| 014 | Informe y exportación | 2026-12-12 |
| 015 | API, MCP, lotes y automatización | 2026-12-12 |
| 016 | Primera versión (0.1.0) con instaladores de Windows, macOS y Linux | 2026-12-25 |

Las specs están en [`spec/completed/`](spec/completed/).

---

## La suite

OGR InfraBlock pertenece a la familia **Block** de OpenGeoRock:

| Programa | Alcance |
|---|---|
| OGR CoreBlock | Núcleo compartido de los programas de bloques de roca |
| OGR SupraBlock | Taludes rocosos: rotura plana, en cuña y por vuelco |
| **OGR InfraBlock** | Cuñas en excavaciones subterráneas |

El resto de la suite: OGR Slip2D (estabilidad de taludes 2D, filtración por
elementos finitos y probabilístico), OGR Data (propiedades de materiales), OGR
FEM2D (elementos finitos elastoplásticos 2D), y OGR Slip3D y OGR FEM3D,
previstos.

---

## Contribuir

Lee [`AGENTS.md`](AGENTS.md) antes de cambiar nada: stack, comandos, las diez
reglas, el flujo de trabajo y lo que no se hace; y la constitución en
[`spec/constitution/`](spec/constitution/). La primera regla es la que más
importa: **el trabajo numérico se valida contra algo externo**, nunca contra
una instantánea de la salida actual. La contribución más valiosa es un caso de
validación: una cuña subterránea cuyo factor de seguridad conozcas por una
publicación, otro programa o un cálculo a mano.

El código asistido por IA se acepta con el mismo criterio que todo lo demás:
si no puedes explicar por qué está una línea, no la envíes.

---

## Licencia

**GNU Affero General Public License v3.0 o posterior** (AGPL-3.0-or-later). El
texto completo está en [`LICENSE`](LICENSE).

En la práctica:

- Puedes usar OGR InfraBlock libremente, **también para trabajo profesional de
  ingeniería**, y cobrar ese trabajo sin pagar ni publicar nada.
- Si lo **modificas** y dejas que otros usen tu versión **a distancia por una
  red** (un servicio web o SaaS), tienes que ofrecerles el código de tu
  versión.
- **No hay garantía de ningún tipo.** Los resultados se contrastan con cálculos
  independientes antes de basar nada en ellos.

Todo fichero Python lleva su identificador SPDX, y un test falla si falta en
alguno.

---

## Equipo

**Samuel Sáez López**: autor, titular del copyright y mantenedor. Ingeniero de
minas y doctorando en la **Universidad Politécnica de Cartagena (UPCT)**, en
el programa *Tecnología y Modelización en Ingeniería Civil, Minera y
Ambiental*.

**Prof. Emilio Trigueros Tornero**: director académico de la investigación
doctoral en la UPCT y colaborador en la dirección científica del proyecto.

Colaboradores: **Universidad Politécnica de Cartagena** (marco académico) e
**IMGA S.L.P.**, Ingeniería Minera, Geológica y Ambiental (colaborador
profesional).

---

## Cómo citarlo

```bibtex
@software{ogr_infrablock,
  author  = {Sáez López, Samuel},
  title   = {{OGR InfraBlock}: open-source stability of rock wedges around
             underground excavations ({OpenGeoRock} suite)},
  year    = {2026},
  url     = {https://github.com/samuelsl27/OGR-InfraBlock},
  note    = {Universidad Politécnica de Cartagena. AGPL-3.0-or-later}
}
```

---

<div align="center">

**[opengeorock.org](https://opengeorock.org)**

© 2026 Samuel Sáez López, Universidad Politécnica de Cartagena ·
AGPL-3.0-or-later

</div>
