# Roadmap

> Borrador (2026-12-06). Las specs están en «borrador»: cada una necesita la
> aprobación de la propietaria antes de su plan.

> El orden por fases de los tres repositorios, y qué necesita cada spec de los
> otros, está en el roadmap de Block (`../../00_ROADMAP.md` desde la carpeta del
> repositorio; no se versiona). Este es el mismo orden visto desde aquí.

Las fases y las versiones de OGR-CoreBlock: fase 2 → `v0.1.0`; fase 3 →
`v0.2.0`; fase 6 → `v0.3.0`. La columna «OGR-CoreBlock» da solo lo que la spec
necesita para construirse (dependencia dura).

| Spec | Qué | OGR-CoreBlock | Fase | Estado |
|---|---|---|---|---|
| 001 | Ventana, proyecto `.ogrib` y esqueleto | C-001, C-012; `ogr_coreblock.testing` y buscador de órdenes (peticiones de S-001) | 1 | **Hecho** (2026-12-08), con OGR-CoreBlock `v0.1.1`; en `spec/completed/`. Cambio del 2026-12-17 con la `v0.1.14`: `StatusLabel` en la barra de estado y las tablas con `ogr_ui.columns` (T34–T36), implementado y validado. Cambio del 2026-12-19 con la `v0.1.19` (Revisión 01, R01-18): la etiqueta fijada y el extra `[mcp]` por debajo de la 2.4, las páginas de las propiedades de junta que no guardan un número fuera de rango y la lupa que sigue al tema sola (decisiones 49–51, T37–T39), implementado y validado |
| 002 | Sección de la excavación | — | 1 | **Hecho** (2026-12-08), con OGR-CoreBlock `v0.1.1`; en `spec/completed/` |
| 003 | Eje y modo de análisis | C-002, C-009, C-016c (norma de diseño, decisión del 2026-12-08) | 2 | **Hecho** (2026-12-08), con OGR-CoreBlock `v0.1.1`; en `spec/completed/` |
| 004 | Juntas y combinaciones | C-002, C-005, C-014, C-016a (C-014 y C-016a con la `v0.1.1`: decisión del 2026-12-08) | 3 | **Hecho** (2026-12-08), con OGR-CoreBlock `v0.1.1`; en `spec/completed/`. El analizador de combinaciones pasa a la 005 |
| 005 | Cuñas de perímetro y de frente | C-004, C-005, C-006 | 3 | **Hecho** (2026-12-08), con OGR-CoreBlock `v0.1.1`; en `spec/completed/`. La longitud finita pasa a la 010; el rendimiento con 200 vértices, pedido a OGR-CoreBlock. Cambio del 2026-12-17 (Revisión 01): Barton-Bandis limitado a 70° (R01-17) y el coeficiente del agua de la norma aplicado (R01-31) (T17–T20), implementado y validado. Cambio del 2026-12-18 (R01-01): la cuña de frente máxima en secciones no convexas, exacta, con aviso si la búsqueda se detiene y los resultados anteriores desfasados (decisión 14, T21–T25), implementado y validado. Cambio del 2026-12-19 (R01-17, completada): el tope de Barton-Bandis con las tensiones in situ, comprobado (decisión 15, T26–T27), validado |
| 011 | Vistas | C-014, C-015 (con la `v0.1.2`: decisión del 2026-12-11); I-006–I-010 blandas (reevaluación) | 3 | **Hecho** (2026-12-11), con OGR-CoreBlock `v0.1.2`; en `spec/completed/`. Cambio del 2026-12-11 con OGR-CoreBlock `v0.1.3` (asas de los bulones sueltos y de la medida, datos emergentes de los bulones en 3D, nombres de panel, cámaras): implementado y validado el mismo día (T19–T27). Cambio (2) del 2026-12-11 con la `v0.1.4`: las reglas en 3D en los ejes locales y el alzado que sigue el trend (T28–T30), implementado y validado. Cambio del 2026-12-17 con la `v0.1.12`: la vista encuadra el túnel con sus cuñas y «Encuadrar todo» (T31, T32), implementado y validado. Cambio del 2026-12-20 (Revisión 01, R01-26): la vista 3D se repinta sola tras cada cambio (arreglo de OGR-CoreBlock `v0.1.10`; aquí, los tests de la ventana: decisión 55, T33–T34), implementado y validado |
| 006 | Superficies del terreno y truncamiento | C-004 | 4 | **Hecho** (2026-12-08), con OGR-CoreBlock `v0.1.2`; en `spec/completed/`. Los bulones, el agua, la cota del terreno, el 3D y el informe pasan a las 009, 007, 008, 011 y 014 |
| 007 | Agua | C-006, C-007 (C-007 con la `v0.1.2`: decisión del 2026-12-08) | 4 | **Hecho** (2026-12-08), con OGR-CoreBlock `v0.1.2`; en `spec/completed/`. Los contornos 3D de presión y las notas en el informe pasan a las 011 y 014 |
| 009 | Sostenimiento de perímetro y frentes | C-008, C-016b (con la `v0.1.2`: decisión del 2026-12-09); I-007, I-008 (reevaluación) | 4 | **Hecho** (2026-12-09), con OGR-CoreBlock `v0.1.2`; en `spec/completed/`. RF-14 y los bulones en 3D pasan a la 011; el resumen en el informe, a la 014. Cambio del 2026-12-19 con la `v0.1.19` (Revisión 01, R01-18): la eficiencia «Linear» con el eje de la excavación y el bulón que la cuña acorta sin fuerza con la eficiencia en uso (decisiones 32–33, T13–T15), implementado y validado |
| 010 | Escalado y filtros | C-013 (con la `v0.1.2`: decisión del 2026-12-09); I-006 (reevaluación) | 4 | **Hecho** (2026-12-09), con OGR-CoreBlock `v0.1.2`; en `spec/completed/`. La «s» y el menú contextual en 3D pasan a la 011; límites y filtros en el informe, a la 014. Cambio del 2026-12-18 (Revisión 01, R01-36): la mayor cuña escalada de una cara curva (cuñas de los vértices, tres picos afinados, la elegida medida como cuña dada; rendimiento a 1000 ms; decisión 31, T11–T16), implementado y validado |
| 014 | Informe y exportación | — (I-005, I-011 duras; reevaluación del 2026-12-11) | 5 | **Hecho** (2026-12-12), con OGR-CoreBlock `v0.1.4`; en `spec/completed/`. Las hojas de cálculo de las 012 y 013 quedan cubiertas. Cambio del 2026-12-19 (Revisión 01, R01-17): la tabla de cuñas dice dónde actuó el tope de Barton-Bandis (decisión 40, T30), implementado y validado |
| 008 | Tensiones in situ | C-005, C-006 (y I-006, I-007 en la reevaluación) | 5 | **Hecho** (2026-12-09), con OGR-CoreBlock `v0.1.2`; en `spec/completed/`. RF-10 pasa a la 009; RF-19 y RF-20 a la 011; la variabilidad a la 012 |
| 012 | Análisis probabilístico | C-010, C-016c (con la `v0.1.3`: decisión del 2026-12-11); I-007–I-011 (reevaluación) | 6 | **Hecho** (2026-12-11), con OGR-CoreBlock `v0.1.3`; en `spec/completed/`. La hoja de cálculo (.xlsx) pasa a la 014; la `v0.1.4` (reglas 3D) toca a la 011. Cambio del 2026-12-17 con la `v0.1.9`: `watch_parent` en los procesos del grupo (T29). Cambio del 2026-12-18 (Revisión 01, R01-30): el grupo de procesos que no se bloquea cuando falta memoria (decisión 45, T30–T31), implementado y validado. Cambio (2) del 2026-12-18 (R01-02): con «escalado según la posición», cada tramo con el dato más desfavorable de las cuñas escaladas que se apoyan en él, buscadas en continuo y con sus bulones (decisión 46, T32–T38), implementado y validado |
| 013 | Orientación del túnel | — (I-005, I-011 duras; reevaluación del 2026-12-11) | 6 | **Hecho** (2026-12-11), con OGR-CoreBlock `v0.1.4`; en `spec/completed/`. La hoja de cálculo (.xlsx) pasa a la 014. Cambio del 2026-12-17 con la `v0.1.9`: `watch_parent` en los procesos del grupo (T20). Cambio del 2026-12-18 (R01-30): el grupo común de la 012 (decisión 38, T21), implementado y validado |
| 015 | API, MCP, lotes y automatización | — (I-001, I-005, I-014 duras; reevaluación del 2026-12-12) | 7 | **Hecho** (2026-12-12), con OGR-CoreBlock `v0.1.4`; en `spec/completed/`. Cambio del 2026-12-14 con la `v0.1.7` (C-017: la automatización del núcleo; escrituras del MCP solo en la carpeta de trabajo): implementado y validado (T18–T27), con la demostración manual del diálogo con un agente |

## Pendiente sin spec

- Plantilla de proyecto «Intersección» de galerías (pospuesta de la spec 003, su RF-22, el
  2026-12-08): necesita una spec propia cuando se decida si entra en la 0.x.

## Hecho

(nada todavía)
