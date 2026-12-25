<!-- SPDX-License-Identifier: AGPL-3.0-or-later -->
# OGR InfraBlock v0.1.1

Three fixes to the [first release](https://github.com/samuelsl27/OGR-InfraBlock/releases/tag/v0.1.0), OGR InfraBlock 0.1.0, the underground
excavation program of the [OpenGeoRock suite](https://opengeorock.org). The
calculations have not changed: a project gives the same results as in 0.1.0.

[Español más abajo](#español)

## What changes

- **macOS: it needs 14.4 or later.** The 0.1.0 installer said 14.0, but the Qt
  libraries it carries are supported from 14.4 on. The installer now asks for it.
- **The names in the Wedges panel are read whole.** After a change of units, or of
  results, a name could stay cut («Lower Right …», without its number) until the
  view or the window changed size.
- **Python API and MCP server:** the help of `water_grid_set` said that a draining
  excavation takes the method `chugh`, which is refused. It now names only
  `modified_chugh`.

To update, install it over 0.1.0. Your projects and settings stay.

## Download

| System | File | How to install it |
|---|---|---|
| Windows 10/11 (x64) | `OGR-InfraBlock-0.1.1-windows-x64-setup.exe` | **Recommended.** Run it and follow the wizard. |
| Windows 10/11 (x64) | `OGR-InfraBlock-0.1.1-windows-x64.msi` | The same program, for administrators who deploy it on many PCs. |
| macOS 14.4+ (Apple Silicon) | `OGR-InfraBlock-0.1.1-macos-arm64.pkg` | The macOS Installer; the app goes to Applications. |
| Debian, Ubuntu (x86_64) | `ogr-infrablock_0.1.1_amd64.deb` | `sudo apt install ./ogr-infrablock_0.1.1_amd64.deb` |
| Fedora, RHEL, openSUSE (x86_64) | `ogr-infrablock-0.1.1-1.x86_64.rpm` | `sudo dnf install ./ogr-infrablock-0.1.1-1.x86_64.rpm` |

Use the `.exe` or the `.msi`, not both: with both, Windows lists the program
twice. In the `.exe` the wizard is in Spanish when Windows is in Spanish; in the
`.msi`, when the regional format is Spanish. Otherwise they are in English.

**The installers are not signed.** The first time, Windows SmartScreen may say
"Windows protected your PC" (*More info* → *Run anyway*), and macOS may refuse to
open the package (System Settings → Privacy & Security → *Open Anyway*).

## Before you rely on a result

The geometry of the wedges, their weight and their factor of safety agree with the
published cases and with the reference program in the situations that the README
lists: [where it is reliable, and where not yet](https://github.com/samuelsl27/OGR-InfraBlock/blob/main/README.md#where-it-is-reliable-and-where-not-yet).
Known defects in this version:

- **Bolts that start exactly at a corner** of the section may not be counted, and
  the factor of safety comes out wrong. Start the pattern a few centimetres away.
- **Shaft with a water table**: a wedge that is long compared with the shaft can
  get a wrong water pressure and factor of safety, also on the unsafe side. Give a
  constant pressure instead.
- **Required support pressure on vertical or nearly vertical faces** can come out
  far too large. It does not change the factor of safety.
- **The statistics dialogs of bolts, shotcrete and in-situ stress open only once**
  per window. Save, close the project and open it again.
- **Probabilistic analysis with variable persistence is slow**: about 9 minutes for
  1,000 samples in one tutorial.

Without OpenGL 3.2 (some virtual machines and remote desktops) the program works,
and the 3D view says that it cannot draw.

Each installer is installed, checked and uninstalled on its own system before it is
published; upgrading is checked on Windows only. There is no warranty: check the results with an independent
calculation before basing a design on them.

---

## Español

Tres arreglos sobre la [primera versión](https://github.com/samuelsl27/OGR-InfraBlock/releases/tag/v0.1.0), OGR InfraBlock 0.1.0, el programa de
excavaciones subterráneas de la [suite OpenGeoRock](https://opengeorock.org). El cálculo no
cambia: un proyecto da los mismos resultados que en la 0.1.0.

### Qué cambia

- **macOS: necesita la 14.4 o posterior.** El instalador de la 0.1.0 decía 14.0, pero las
  bibliotecas de Qt que lleva se admiten desde la 14.4. Ahora el instalador la exige.
- **Los nombres del panel Cuñas se leen enteros.** Tras cambiar de unidades o de resultados,
  un nombre podía quedar cortado, sin su número, hasta cambiar de vista o de tamaño.
- **API de Python y servidor MCP:** la ayuda de `water_grid_set` decía que una excavación
  drenante admite el método `chugh`, que se rechaza. Ahora solo nombra `modified_chugh`.

Para actualizar, instálala encima de la 0.1.0. Tus proyectos y ajustes se conservan.

### Descarga

| Sistema | Archivo | Cómo se instala |
|---|---|---|
| Windows 10/11 (x64) | `OGR-InfraBlock-0.1.1-windows-x64-setup.exe` | **Recomendado.** Ejecútalo y sigue el asistente. |
| Windows 10/11 (x64) | `OGR-InfraBlock-0.1.1-windows-x64.msi` | El mismo programa, para administradores que lo despliegan en muchos equipos. |
| macOS 14.4+ (Apple Silicon) | `OGR-InfraBlock-0.1.1-macos-arm64.pkg` | El Instalador de macOS; la aplicación queda en Aplicaciones. |
| Debian, Ubuntu (x86_64) | `ogr-infrablock_0.1.1_amd64.deb` | `sudo apt install ./ogr-infrablock_0.1.1_amd64.deb` |
| Fedora, RHEL, openSUSE (x86_64) | `ogr-infrablock-0.1.1-1.x86_64.rpm` | `sudo dnf install ./ogr-infrablock-0.1.1-1.x86_64.rpm` |

Usa el `.exe` o el `.msi`, no los dos: con ambos, Windows muestra el programa dos
veces. En el `.exe`, el asistente sale en español si Windows está en español; en el
`.msi`, si lo está el formato regional. En otro caso salen en inglés.

**Los instaladores no están firmados.** La primera vez, SmartScreen puede decir
«Windows protegió su PC» (*Más información* → *Ejecutar de todas formas*) y macOS puede
negarse a abrir el paquete (Ajustes del Sistema → Privacidad y seguridad → *Abrir
igualmente*).

### Antes de fiarte de un resultado

La geometría de las cuñas, su peso y su factor de seguridad coinciden con los casos
publicados y con el programa de referencia en las situaciones que detalla el README:
[dónde es fiable y dónde todavía no](https://github.com/samuelsl27/OGR-InfraBlock/blob/main/README.es.md#dónde-es-fiable-y-dónde-todavía-no).
Defectos conocidos de esta versión:

- **Los bulones que empiezan justo en una esquina** de la sección pueden no contarse, y
  el factor de seguridad sale mal. Empieza la malla unos centímetros más allá.
- **Pozo con nivel freático**: una cuña larga respecto al pozo puede recibir una presión
  de agua y un factor de seguridad erróneos, también del lado inseguro. Da una presión
  constante en su lugar.
- **La presión de sostenimiento necesaria en caras verticales o casi verticales** puede
  salir demasiado grande. No cambia el factor de seguridad.
- **Los diálogos de estadística de bulones, gunita y tensiones in situ se abren una sola
  vez** por ventana. Guarda, cierra el proyecto y vuelve a abrirlo.
- **El probabilístico con persistencia variable es lento**: unos 9 minutos para 1000
  muestras en un tutorial.

Sin OpenGL 3.2 (algunas máquinas virtuales y escritorios remotos) el programa funciona, y
la vista 3D dice que no puede dibujar.

Cada instalador se instala, comprueba y desinstala en su sistema antes de publicarse; la
actualización se comprueba solo en Windows. No hay garantía: contrasta los resultados con un cálculo independiente antes
de basar un diseño en ellos.
