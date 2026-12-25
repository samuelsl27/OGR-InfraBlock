# Spec 016 — Primera versión (v0.1.0) con instaladores de Windows, macOS y Linux

> Estado: hecha (2026-12-25). Pedida el 2026-12-25 en una sola orden (spec, plan, tareas e implementación): una
> versión publicada de InfraBlock con «los instalables de los programas como Slip2D, Data o SupraBlock», `.exe` y
> `.msi` para Windows y además Linux y macOS, «como el software profesional», con asistente y el logo del programa.
> Sigue lo ya decidido para esos programas: sin firmar, solo la aplicación (sin servidor MCP), asistente en español o
> inglés, para todos los usuarios o solo para el actual.

## Dependencias

Empaquetado, no cálculo: fuera de las fases del roadmap de Block. Duras: 001 (proyecto, única instancia, icono), 005
(cuñas de la autocomprobación), 011 (vista 3D), 012 (procesos) y 014 (informe), todas en `spec/completed/`.

## Contexto y objetivo

InfraBlock solo se podía usar con pip desde el código y su versión era la 0.0.0. Una versión etiquetada con instaladores
permite usarlo sin Python y citar una versión fija.

## Historias de usuario

- H1: descargo un instalador, sigo un asistente y encuentro OGR InfraBlock en el menú de mi sistema.
- H2: lo instalo en Windows sin ser administrador.
- H3: abro un proyecto `.ogrib` con doble clic.
- H4: como administrador, lo despliego en silencio en muchos equipos.
- H5: lo actualizo y lo desinstalo sin perder mis proyectos ni mis ajustes.

## Requisitos funcionales (EARS)

- **RF-1** (evento): CUANDO se suba la etiqueta de una versión, EL SISTEMA construirá y publicará en GitHub, con las
  notas de esa versión, cinco instaladores: `.exe` y `.msi` (Windows x64), `.pkg` (macOS Apple Silicon), `.deb` y
  `.rpm` (Linux x86_64). La primera versión es la 0.1.0.
- **RF-2** (no deseado): SI la etiqueta no coincide con `ogr_infrablock.__version__` (el único sitio de la versión) o
  faltan sus notas, ENTONCES EL SISTEMA no publicará nada y lo dirá.
- **RF-3** (ubicuo): EL SISTEMA mostrará el icono del programa, y ninguna imagen por defecto de la herramienta, en los
  asistentes de Windows y en el instalador de macOS.
- **RF-4** (ubicuo): EL SISTEMA mostrará el asistente de Windows en español si el idioma del usuario es el español y en
  inglés en otro caso: en el `.exe`, el de la interfaz de Windows; en el `.msi`, el del formato regional, que es el que
  usa Windows Installer.
- **RF-5** (ubicuo): EL SISTEMA preguntará en Windows si se instala para todos o solo para el usuario actual (solo lo
  primero pide permisos), pondrá el programa en el menú Inicio y, solo si se marca, en el escritorio.
- **RF-6** (ubicuo): EL SISTEMA dará para macOS 14.4 o posterior un `.pkg` con bienvenida, licencia y fondo del programa,
  que deja la aplicación en Aplicaciones con un guion para desinstalarla.
- **RF-7** (ubicuo): EL SISTEMA dará para Linux un `.deb` y un `.rpm` que el gestor de paquetes instala, actualiza y
  quita, con la entrada del menú, los iconos y la orden `ogr-infrablock`.
- **RF-8** (ubicuo): EL SISTEMA vinculará `.ogrib` al programa instalado, con su icono y su nombre de tipo. En macOS, el
  archivo que entrega el Finder se abre en su ventana y la ventana vacía inicial se cierra solo si nadie la ha tocado.
- **RF-9** (evento): CUANDO se abra un proyecto con doble clic, EL SISTEMA abrirá ese proyecto, también con espacios y
  acentos en la ruta.
- **RF-10** (ubicuo): EL SISTEMA dirá en los dos README qué archivo elegir, que no están firmados, qué aviso saldrá y
  cómo se desinstala.
- **RF-11** (evento): CUANDO se instale una versión más nueva, EL SISTEMA sustituirá la anterior sin dejar dos entradas.
- **RF-12** (no deseado): SI se intenta instalar en Windows una versión más antigua que la instalada, ENTONCES EL
  SISTEMA no instalará nada y lo dirá.
- **RF-13** (evento): CUANDO se desinstale, EL SISTEMA quitará sus archivos, accesos y vínculo, y conservará los
  proyectos y los ajustes.
- **RF-14** (estado): MIENTRAS se instale en silencio en Windows, EL SISTEMA instalará para todos salvo que se pida
  solo para el usuario actual.
- **RF-15** (evento): CUANDO se ejecute con `--self-test INFORME.json`, EL SISTEMA comprobará, sin pantalla ni tocar los
  ajustes, dos soluciones cerradas de cuñas, el probabilístico en procesos, un proyecto, los iconos, la ventana con su
  vista 3D y el informe en PDF, y saldrá con 0 solo si todo pasa.
- **RF-16** (ubicuo): EL SISTEMA instalará, comprobará con RF-15 y desinstalará cada instalador en su sistema antes de
  publicarlo; en Windows, también la actualización y el doble clic.
- **RF-17** (ubicuo): EL SISTEMA instalará con el programa la licencia, los avisos de las bibliotecas y un README con el
  enlace al código de esa versión.
- **RF-18** (no deseado): SI el equipo no da OpenGL 3.2, ENTONCES EL SISTEMA abrirá igual y la vista 3D lo dirá.

## Requisitos no funcionales

- Sin cambios en el cálculo. La autocomprobación compara con soluciones cerradas (regla 1).
- Herramientas de compilación, no dependencias del programa: PyInstaller (extra `build`), Inno Setup 6, WiX 7,
  `pkgbuild`/`productbuild`, `dpkg-deb` y `rpmbuild`.
- Sin telemetría ni red. Ningún archivo nombra al programa de referencia (regla 9).
- La suite no corre en el workflow de la versión: lee casos que no se publican. Se corre en el PC de desarrollo antes de
  la etiqueta.

## Casos límite

- El programa abierto al actualizar o desinstalar en Windows: el instalador pide cerrarlo.
- El `.exe` y el `.msi` instalados a la vez: dos entradas; el README pide usar uno.
- Formato regional en inglés con Windows en español: el `.msi` sale en inglés (RF-4).

## Fuera de alcance

- Firmar los instaladores; Mac con Intel; Linux en ARM; tiendas y repositorios de paquetes; actualización automática.
- El servidor MCP y la API de Python en los instaladores: siguen con pip.

## Dudas abiertas

Ninguna.
