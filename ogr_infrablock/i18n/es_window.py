# SPDX-License-Identifier: AGPL-3.0-or-later
# Copyright (C) 2026 Samuel Sáez López — Universidad Politécnica de Cartagena
"""Spanish of the window: menus, actions, tool bar, status bar and questions (spec 001)."""

ES: dict[str, str] = {
    # menus (RF-31)
    "File": "Archivo",
    "Edit": "Editar",
    "View": "Ver",
    "Geometry": "Geometría",
    "Joints": "Juntas",
    "Statistics": "Estadística",
    "Tools": "Herramientas",
    "Support": "Sostenimiento",
    "Window": "Ventana",
    "Help": "Ayuda",
    "Main": "Principal",
    # actions and what they do (RF-17)
    "New": "Nuevo",
    "Create the default project in a new window": "Crea el proyecto por defecto en una ventana nueva",
    "Open...": "Abrir...",
    "Open": "Abrir",
    "Open a project file": "Abre un fichero de proyecto",
    "Open Recent": "Abrir reciente",
    "No recent files": "Ningún fichero reciente",
    "No project has been opened or saved yet": "Todavía no se ha abierto ni guardado ningún proyecto",
    "«{name}» is no longer there: taken off the list": "«{name}» ya no está: se quita de la lista",
    "Open File Location": "Abrir la carpeta del fichero",
    "Open the folder of the project's file in the file explorer":
        "Abre en el explorador la carpeta del fichero del proyecto",
    "The project has never been saved: it has no folder yet":
        "El proyecto no se ha guardado nunca: todavía no tiene carpeta",
    "Save": "Guardar",
    "Save the project": "Guarda el proyecto",
    "Save As...": "Guardar como...",
    "Save the project in another file": "Guarda el proyecto en otro fichero",
    "Saved {name}": "Guardado {name}",
    "Close this project": "Cierra este proyecto",
    "Preferences...": "Preferencias...",
    "Language and theme of the program": "Idioma y tema del programa",
    "Exit": "Salir",
    "Close every project and leave the program": "Cierra todos los proyectos y sale del programa",
    "Undo": "Deshacer",
    "Undo: {step}": "Deshacer: {step}",
    "Undo the last change of the model": "Deshace el último cambio del modelo",
    "Redo": "Rehacer",
    "Redo: {step}": "Rehacer: {step}",
    "Redo the change undone last": "Rehace el último cambio deshecho",
    "History...": "Historial...",
    "Every change of the model, to go back to any of them": "Todos los cambios del modelo, para volver a cualquiera",
    "The model has not been changed yet": "Todavía no se ha cambiado el modelo",
    "Toolbar": "Barra de herramientas",
    "Show or hide the toolbar": "Muestra u oculta la barra de herramientas",
    "Status Bar": "Barra de estado",
    "Show or hide the status bar": "Muestra u oculta la barra de estado",
    "Compute": "Calcular",
    "Compute the results that do not belong to the model":
        "Calcula los resultados que no corresponden al modelo",
    "The results already belong to the model": "Los resultados ya corresponden al modelo",
    "There is no analysis to compute yet": "Todavía no hay ningún análisis que calcular",
    "Auto Compute": "Cálculo automático",
    "Compute again after every change of the model": "Vuelve a calcular después de cada cambio del modelo",
    "Project Settings...": "Ajustes del proyecto...",
    "Units, analyses, mode, end wedges and design of the project":
        "Unidades, análisis, modo, cuñas de frente y diseño del proyecto",
    "About OGR InfraBlock": "Acerca de OGR InfraBlock",
    "The versions of the program and of its parts, its author and its licence":
        "Las versiones del programa y de sus partes, su autor y su licencia",
    # decision 74: the documentation in the browser and the dialog «About»
    "Help Topics": "Temas de ayuda",
    "Open the documentation of the program in the browser": "Abre la documentación del programa en el navegador",
    "Opening in your browser: {url}": "Se abre en el navegador: {url}",
    "No browser could be opened; the address is {url}":
        "No se ha podido abrir ningún navegador; la dirección es {url}",
    "OpenGeoRock suite": "Suite OpenGeoRock",
    "Version": "Versión",
    "Core": "Núcleo",
    "Interface": "Interfaz",
    "Licence": "Licencia",
    "Institution": "Institución",
    "Website": "Sitio web",
    "OGR InfraBlock is an open-source program for the stability of the wedges that three joint sets form around "
    "underground excavations: tunnels of any axis and vertical shafts. It is part of OpenGeoRock, a suite of "
    "geotechnical programs.":
        "OGR InfraBlock es un programa de código abierto para la estabilidad de las cuñas que forman tres familias de "
        "juntas alrededor de las excavaciones subterráneas: túneles de eje cualquiera y pozos verticales. Forma parte "
        "de OpenGeoRock, una suite de programas geotécnicos.",
    "© 2026 Samuel Sáez López. Released under the GNU Affero General Public License v3.0 or later.":
        "© 2026 Samuel Sáez López. Publicado con la licencia GNU Affero General Public License v3.0 o posterior.",
    "You may use it freely, also for professional engineering work. If you modify it and let others use your version "
    "remotely over a network, you must offer them its source.":
        "Se puede usar libremente, también para trabajo profesional de ingeniería. Quien lo modifique y deje que otros "
        "usen su versión a distancia por una red tiene que ofrecerles su código.",
    "There is no warranty of any kind: check the results against independent calculations before relying on them.":
        "No hay garantía de ningún tipo: los resultados deben comprobarse con cálculos independientes antes de basar "
        "nada en ellos.",
    "Bring this project's window to the front": "Trae al frente la ventana de este proyecto",
    # the title and the status bar (RF-32)
    "{name}[*] — OGR InfraBlock": "{name}[*] — OGR InfraBlock",
    "Ready": "Listo",
    "Computing": "Calculando",
    "Results not computed": "Resultados sin calcular",
    "{quantity}: {unit}": "{quantity}: {unit}",
    # the questions (RF-11, RF-15)
    "Unsaved changes": "Cambios sin guardar",
    "«{name}» has changes that are not saved.": "«{name}» tiene cambios sin guardar.",
    "Don't Save": "No guardar",
    "File changed on disk": "Fichero cambiado en el disco",
    "«{name}» has changed on disk since it was opened or saved. Saving now would replace those changes.":
        "«{name}» ha cambiado en el disco desde que se abrió o se guardó. Guardar ahora sustituiría esos "
        "cambios.",
    "Overwrite": "Sobrescribir",
    "OGR InfraBlock projects (*.ogrib)": "Proyectos de OGR InfraBlock (*.ogrib)",
    "Open Project": "Abrir proyecto",
    "Save Project As": "Guardar proyecto como",
    # spec 001, decisions 62 and 66 (R01-11, RF-1, RF-7): putting the windows, and a name with another extension
    "Cascade": "Cascada",
    "Every project window down and right of the one before":
        "Cada ventana de proyecto abajo y a la derecha de la anterior",
    "Tile Side by Side": "Mosaico en columnas",
    "Every project window beside the others, filling the screen":
        "Las ventanas de proyecto una al lado de otra, llenando la pantalla",
    "Tile Stacked": "Mosaico en filas",
    "Every project window above the others, filling the screen":
        "Las ventanas de proyecto una encima de otra, llenando la pantalla",
    "There is only one project open": "Solo hay un proyecto abierto",
    "«{name}» is already there. Replace it?": "«{name}» ya existe. ¿Reemplazarlo?",
    "Replace": "Reemplazar",
    # spec 001, decision 65 (R01-11, RF-6): the tip of a button of the bar, its name and its shortcut
    "{name} ({shortcut})": "{name} ({shortcut})",
}
