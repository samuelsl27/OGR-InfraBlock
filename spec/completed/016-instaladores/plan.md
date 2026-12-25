# Plan 016 — Instaladores de Windows, macOS y Linux

> Los archivos de `packaging/` parten de los de OGR Slip2D (los cinco instaladores) y de las mejoras de OGR SupraBlock en
> Windows, VTK y los procesos.

## Decisiones

| Decisión | Alternativa descartada y por qué | RF |
|---|---|---|
| La versión solo en `ogr_infrablock/__init__.py`; `build.py --check-tag` la compara con la etiqueta | Escribirla también en `pyproject.toml`: dos sitios que pueden discrepar | RF-1, RF-2 |
| PyInstaller en una carpeta, con todos los submódulos de `ogr_infrablock`, `ogr_coreblock` y `ogr_ui` y sin el servidor MCP | Un solo archivo: se descomprime en cada arranque y no deja sustituir Qt (LGPL) | RF-1, RF-17 |
| `freeze_support()` primero en `launcher.py` | Un solo proceso: más lento y distinto de pip | RF-15 |
| Identificadores propios: `AppId` `41AC819B-…`, `UpgradeCode` `B108D512-…`, `org.opengeorock.infrablock` | Los de otro programa: un instalador quitaría el otro | RF-8, RF-11, RF-12 |
| Las imágenes de los asistentes se generan del icono en cada compilación | Guardarlas: se quedarían atrás si cambia el icono | RF-3 |
| Mínimo macOS 14.4, el que da la documentación de Qt 6.12 (la 0.1.0 decía 14.0; cambio del 2026-12-25) | 12.0: se instalaría en un sistema donde no arranca | RF-6 |
| La aplicación de macOS se vuelve a sellar (ad hoc) después de añadirle archivos, y se verifica | Dejar el sello de PyInstaller: queda roto | RF-6, RF-16 |
| `FileOpenFilter` recoge el archivo del Finder (`QFileOpenEvent`) | Solo argumentos: en macOS el doble clic no los usa | RF-8, RF-9 |
| La sonda de OpenGL es la de OGR-CoreBlock (`--opengl-probe`) | Una copia local, como tuvo SupraBlock: el núcleo ya la trae | RF-18 |
| Sin `.zip` portátil, como OGR Slip2D | Un sexto archivo que nadie ha pedido | RF-1 |

## Archivos

`packaging/` (`build.py`, `check_installers.py`, `launcher.py`, `ogr-infrablock.spec`, textos, `windows/`, `macos/`,
`linux/`), `.github/workflows/release.yml`, `ogr_infrablock/gui/selftest.py`, `ogr_infrablock/gui/file_open.py`,
`ogr_infrablock/__main__.py`, `docs/changelog/`, los README.

## Tests

`tests/test_packaging.py` comprueba las definiciones, la autocomprobación desde el código, el doble clic de macOS y los
README. Los instaladores reales: `packaging/check_installers.py`, en el PC de desarrollo y en el workflow.
