# Tareas 016 — Instaladores de Windows, macOS y Linux

- [x] **T1** Versión 0.1.0 en un solo sitio, extra `build`, notas de la versión (RF-1, RF-2).
- [x] **T2** Autocomprobación (`gui/selftest.py`, `--self-test`) y sonda de OpenGL del núcleo (RF-15, RF-18).
- [x] **T3** Archivo del Finder en macOS (`gui/file_open.py`) (RF-8, RF-9).
- [x] **T4** Congelado con PyInstaller y `build.py` (RF-1, RF-17).
- [x] **T5** Windows: Inno Setup, WiX, imágenes y textos en los dos idiomas (RF-3 a RF-5, RF-8, RF-11 a RF-14).
- [x] **T6** macOS `.pkg` y Linux `.deb` y `.rpm` (RF-6 a RF-8, RF-13).
- [x] **T7** `check_installers.py` y workflow `release` (RF-1, RF-2, RF-16).
- [x] **T8** README, notas, AGENTS y roadmap (RF-10).
- [x] **T9** Validación.

## Validación (2026-12-25)

| Qué | Dónde | Resultado |
|---|---|---|
| Suite entera | PC de desarrollo | 1612 tests, ningún fallo |
| Programa congelado, `--self-test` | PC de desarrollo | las seis comprobaciones |
| `.exe` y `.msi`, solo para el usuario actual: instalar, autocomprobación, doble clic en un `.ogrib` con «ú», actualizar, rechazar una versión anterior y desinstalar | PC de desarrollo, Windows en español | todas |
| Los cinco instaladores: instalar, autocomprobación, vínculo de `.ogrib` y desinstalar; en Windows, en los dos modos, con actualización y doble clic | workflow `release`, ejecución 51763621831 (Windows, macOS 15, Ubuntu 22.04, Fedora) | todas; en Fedora, sin OpenGL 3.2, la vista 3D lo dice (RF-18) |
| Sin comprobar: actualizar en macOS y Linux (lo hacen su Instalador y su gestor de paquetes) y el doble clic del Finder con el programa instalado (solo su test, con el suceso de Qt) | — | pendiente de un uso real |

Encontrado al validar: la ventana inicial podía cerrarse al abrir un archivo desde el Finder aunque tuviera un cambio
sin mostrar aún en el título; ahora se mira el documento, no el título (test de RF-8).

## Validación de la 0.1.1 (2026-12-25)

Cambia el mínimo de macOS (14.4) y lleva R02-20 y R02-21. Suite entera: 1615 tests, ningún fallo. En el PC de desarrollo,
la 0.1.1 instalada encima de la 0.1.0 publicada, con el `.exe` y con el `.msi`, solo para el usuario actual: una sola
entrada, la autocomprobación pasa y al desinstalar no queda nada.
