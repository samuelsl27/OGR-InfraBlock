OGR InfraBlock {version}
========================

Stability of rock wedges around underground excavations (tunnels and
shafts), of the OpenGeoRock suite.
Estabilidad de cunas de roca en excavaciones subterraneas (tuneles y
pozos), de la suite OpenGeoRock.

(c) 2026 Samuel Saez Lopez, Universidad Politecnica de Cartagena.
Free software: GNU Affero General Public License, version 3 or later
(LICENSE.txt). Software libre: licencia AGPL-3.0 o posterior.

Source code of this version / codigo fuente de esta version:
  {repository}/tree/v{version}
Bundled libraries and their licences / bibliotecas incluidas y sus
licencias: THIRD-PARTY-NOTICES.md


Installing
----------

* Windows: run OGR-InfraBlock-{version}-windows-x64-setup.exe and choose
  "Install for me only" (no administrator rights) or "Install for all
  users". The .msi does the same and suits deployments
  ("msiexec /i OGR-InfraBlock-{version}-windows-x64.msi /qn" installs for all
  users; add MSIINSTALLPERUSER=1 for the current user). Use one of the
  two, not both. OGR InfraBlock then appears in the Start menu, .ogrib projects
  open with a double click, and it is uninstalled from Settings > Apps.
  Neither is signed, so the first time Windows SmartScreen may say
  "Windows protected your PC": choose "More info" and then "Run anyway".
* macOS 14.4 or later (Apple Silicon): open OGR-InfraBlock-{version}-macos-arm64.pkg and
  follow the installer; OGR InfraBlock goes to Applications. It is not signed
  by Apple, so the first time macOS refuses to open the package: go to
  System Settings > Privacy & Security and choose "Open Anyway". To
  uninstall it, run in Terminal:
    sudo "/Applications/OGR InfraBlock.app/Contents/Resources/uninstall.sh"
* Linux (x86_64): install the package of your distribution,
    sudo apt install ./ogr-infrablock_{version}_amd64.deb    (Debian, Ubuntu)
    sudo dnf install ./ogr-infrablock-{version}-1.x86_64.rpm (Fedora, RHEL)
  OGR InfraBlock appears in the applications menu and "ogr-infrablock" runs it
  from a terminal. Uninstall it with "sudo apt remove ogr-infrablock" or
  "sudo dnf remove ogr-infrablock".

Uninstalling keeps your projects and your settings. The 3D views need
OpenGL 3.2; without it the program works and says so in the view.


Instalar
--------

* Windows: ejecuta OGR-InfraBlock-{version}-windows-x64-setup.exe y elige
  "Instalar solo para mi" (sin permisos de administrador) o "Instalar
  para todos los usuarios". El .msi hace lo mismo y sirve para
  despliegues ("msiexec /i OGR-InfraBlock-{version}-windows-x64.msi /qn"
  instala para todos; con MSIINSTALLPERUSER=1, para el usuario actual).
  Usa uno de los dos, no ambos. OGR InfraBlock aparece en el menu Inicio, los
  proyectos .ogrib se abren con doble clic y se desinstala desde
  Configuracion > Aplicaciones. Ninguno esta firmado: la primera vez
  Windows SmartScreen puede decir "Windows protegio su PC"; elige "Mas
  informacion" y despues "Ejecutar de todas formas".
* macOS 14.4 o posterior (Apple Silicon): abre OGR-InfraBlock-{version}-macos-arm64.pkg y
  sigue el instalador; OGR InfraBlock queda en Aplicaciones. No esta firmado
  por Apple: la primera vez macOS no abre el paquete; ve a Ajustes del
  Sistema > Privacidad y seguridad y elige "Abrir igualmente". Para
  desinstalarlo, ejecuta en el Terminal:
    sudo "/Applications/OGR InfraBlock.app/Contents/Resources/uninstall.sh"
* Linux (x86_64): instala el paquete de tu distribucion,
    sudo apt install ./ogr-infrablock_{version}_amd64.deb    (Debian, Ubuntu)
    sudo dnf install ./ogr-infrablock-{version}-1.x86_64.rpm (Fedora, RHEL)
  OGR InfraBlock aparece en el menu de aplicaciones y "ogr-infrablock" lo abre
  desde un terminal. Se desinstala con "sudo apt remove ogr-infrablock" o
  "sudo dnf remove ogr-infrablock".

Al desinstalar se conservan tus proyectos y tus ajustes. Las vistas 3D
necesitan OpenGL 3.2; sin el, el programa funciona y la vista lo dice.


The MCP server for AI agents and the Python API are not in the
installers: install the program with pip from the source code
("python -m pip install .[mcp]" in a copy of the repository).
El servidor MCP para agentes de IA y la API de Python no van en los
instaladores: instala el programa con pip desde el codigo fuente
("python -m pip install .[mcp]" en una copia del repositorio).
