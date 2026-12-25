<!-- SPDX-License-Identifier: AGPL-3.0-or-later -->
# OGR InfraBlock v0.1.0

The first release of OGR InfraBlock, the underground excavation program of the
[OpenGeoRock suite](https://opengeorock.org): stability of the rock wedges that
three joint sets form around tunnels and shafts, with their support. It installs
on Windows, macOS and Linux like any other program, without Python.

[Español más abajo](#español)

## Download

| System | File | How to install it |
|---|---|---|
| Windows 10/11 (x64) | `OGR-InfraBlock-0.1.0-windows-x64-setup.exe` | **Recommended.** Run it and follow the wizard. |
| Windows 10/11 (x64) | `OGR-InfraBlock-0.1.0-windows-x64.msi` | The same program, for administrators who deploy it on many PCs. |
| macOS 14+ (Apple Silicon) | `OGR-InfraBlock-0.1.0-macos-arm64.pkg` | The macOS Installer; the app goes to Applications. |
| Debian, Ubuntu (x86_64) | `ogr-infrablock_0.1.0_amd64.deb` | `sudo apt install ./ogr-infrablock_0.1.0_amd64.deb` |
| Fedora, RHEL, openSUSE (x86_64) | `ogr-infrablock-0.1.0-1.x86_64.rpm` | `sudo dnf install ./ogr-infrablock-0.1.0-1.x86_64.rpm` |

Use the `.exe` or the `.msi`, not both: with both, Windows lists the program
twice. In the `.exe` the wizard is in Spanish when Windows is in Spanish; in the
`.msi`, when the regional format is Spanish. Otherwise they are in English.

**The installers are not signed.** The first time, Windows SmartScreen may say
"Windows protected your PC" (*More info* → *Run anyway*), and macOS may refuse to
open the package (System Settings → Privacy & Security → *Open Anyway*).

## What's in it

- **The wedges**: the largest ones around a tunnel of any axis or a vertical
  shaft, and at its ends, with their factor of safety, failure mode and the support
  pressure they need.
- **What acts on them**: water, seismic force, in-situ stress, bolts of seven
  types, shotcrete and pressures; scaling to trace length or persistence; ground
  surface and truncation planes.
- **Analyses**: joint combinations, probabilistic, and the direction of the tunnel.
- **Output**: 3D views, stereonet, charts, a report (PDF, HTML, text), CSV, `.xlsx`
  and 3D DXF. In English and Spanish, with light and dark themes.
- **Installers**: a wizard with the program's icon and licence, for all users or
  only for you on Windows (the second needs no administrator rights); an entry in
  the menu; `.ogrib` projects open with a double click; a newer version replaces
  the installed one; uninstalling keeps your projects and settings.
- **For administrators**: `msiexec /i OGR-InfraBlock-0.1.0-windows-x64.msi /qn`
  installs for all users, and `MSIINSTALLPERUSER=1` only for the current one. The
  `.exe` takes `/VERYSILENT` with `/ALLUSERS` or `/CURRENTUSER`.

The MCP server for AI agents and the Python API are not in the installers: they
come with the [source code](https://github.com/samuelsl27/OGR-InfraBlock/blob/main/README.md#from-the-source-code).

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

La primera versión de OGR InfraBlock, el programa de excavaciones subterráneas de la
[suite OpenGeoRock](https://opengeorock.org): estabilidad de las cuñas de roca que
tres familias de juntas forman alrededor de túneles y pozos, con su sostenimiento. Se
instala en Windows, macOS y Linux como cualquier programa, sin Python.

### Descarga

| Sistema | Archivo | Cómo se instala |
|---|---|---|
| Windows 10/11 (x64) | `OGR-InfraBlock-0.1.0-windows-x64-setup.exe` | **Recomendado.** Ejecútalo y sigue el asistente. |
| Windows 10/11 (x64) | `OGR-InfraBlock-0.1.0-windows-x64.msi` | El mismo programa, para administradores que lo despliegan en muchos equipos. |
| macOS 14+ (Apple Silicon) | `OGR-InfraBlock-0.1.0-macos-arm64.pkg` | El Instalador de macOS; la aplicación queda en Aplicaciones. |
| Debian, Ubuntu (x86_64) | `ogr-infrablock_0.1.0_amd64.deb` | `sudo apt install ./ogr-infrablock_0.1.0_amd64.deb` |
| Fedora, RHEL, openSUSE (x86_64) | `ogr-infrablock-0.1.0-1.x86_64.rpm` | `sudo dnf install ./ogr-infrablock-0.1.0-1.x86_64.rpm` |

Usa el `.exe` o el `.msi`, no los dos: con ambos, Windows muestra el programa dos
veces. En el `.exe`, el asistente sale en español si Windows está en español; en el
`.msi`, si lo está el formato regional. En otro caso salen en inglés.

**Los instaladores no están firmados.** La primera vez, SmartScreen puede decir
«Windows protegió su PC» (*Más información* → *Ejecutar de todas formas*) y macOS puede
negarse a abrir el paquete (Ajustes del Sistema → Privacidad y seguridad → *Abrir
igualmente*).

### Qué trae

- **Las cuñas**: las mayores alrededor de un túnel de eje cualquiera o de un pozo
  vertical, y en sus frentes, con su factor de seguridad, su modo de rotura y la presión
  de sostenimiento que necesitan.
- **Lo que actúa en ellas**: agua, fuerza sísmica, tensiones in situ, bulones de siete
  tipos, gunita y presiones; escalado a la longitud de traza o a la persistencia;
  superficie del terreno y planos de truncamiento.
- **Análisis**: combinaciones de juntas, probabilístico y dirección del túnel.
- **Salida**: vistas 3D, estereográfica, gráficas, informe (PDF, HTML, texto), CSV,
  `.xlsx` y DXF 3D. En español e inglés, con tema claro y oscuro.
- **Instaladores**: asistente con el icono y la licencia del programa, para todos los
  usuarios o solo para ti en Windows (lo segundo no pide permisos de administrador);
  entrada en el menú; los proyectos `.ogrib` se abren con doble clic; una versión nueva
  sustituye a la instalada; al desinstalar se conservan tus proyectos y ajustes.
- **Para administradores**: `msiexec /i OGR-InfraBlock-0.1.0-windows-x64.msi /qn` instala
  para todos los usuarios, y con `MSIINSTALLPERUSER=1`, solo para el actual. El `.exe`
  admite `/VERYSILENT` con `/ALLUSERS` o `/CURRENTUSER`.

El servidor MCP para agentes de IA y la API de Python no van en los instaladores: vienen
con el [código fuente](https://github.com/samuelsl27/OGR-InfraBlock/blob/main/README.es.md#desde-el-código-fuente).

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
