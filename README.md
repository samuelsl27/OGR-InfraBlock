<!-- SPDX-License-Identifier: AGPL-3.0-or-later -->

<div align="center">

<img src="docs/images/ogr-infrablock.svg" alt="OGR InfraBlock logo" width="96">

# OGR InfraBlock

### part of the **OpenGeoRock** suite

**Open-source geotechnical software, built in the open.**

Stability of rock wedges around underground excavations (tunnels of any
axis and vertical shafts) formed by three joint sets. Written in Python,
readable, tested and free.

[![release](https://img.shields.io/badge/release-0.1.1-blue)](#download-and-install)
[![platforms](https://img.shields.io/badge/Windows%20%C2%B7%20macOS%20%C2%B7%20Linux-installers-informational)](#download-and-install)
[![tests](https://img.shields.io/badge/tests-1615%20pass-brightgreen)](#tests)
[![specs](https://img.shields.io/badge/specs-16%20of%2016%20done-blue)](#how-it-is-built)
[![licence](https://img.shields.io/badge/licence-AGPL--3.0--or--later-blue)](LICENSE)
[![python](https://img.shields.io/badge/python-3.11%2B-informational)](#from-the-source-code)

**English** · [Español](README.es.md)

[opengeorock.org](https://opengeorock.org) ·
[Documentation](https://opengeorock.org/docs/infrablock/index.html) ·
[What it is for](#what-it-is-for-and-what-it-is-not-for) ·
[Where it is reliable](#where-it-is-reliable-and-where-not-yet) ·
[What it does](#what-ogr-infrablock-does) ·
[Validation](#validation) ·
[Download](#download-and-install) ·
[Tests](#tests) ·
[Licence](#licence)

<img src="docs/images/wedges-3d-en.png" alt="3D view of a ramp in four panels: plan, perspective, front and side. The roof wedge is green, the floor wedge pink, and there are smaller wedges on the walls and ends, with the bolts in blue. The side panel lists each wedge with its factor of safety, weight and pressure" width="860">

</div>

---

## Why it exists

Almost every program a geotechnical engineer depends on is closed, expensive
and opaque: a black box at the centre of decisions about dams, slopes,
tunnels and foundations. When a roof wedge comes out with a factor of safety
of 1.3, there is no way to read *why*.

OpenGeoRock rebuilds those tools in the open: a computation core in plain
Python, a desktop interface and a test suite anyone can inspect. Results can
be checked instead of believed.

**OGR InfraBlock** is the underground program of the suite's rock-block
family. Three joint sets cut the rock around an opening into blocks; some of
them are free to fall or slide into it. The program finds those wedges
(Goodman & Shi 1985, block theory; Hoek & Brown 1980), computes their factor
of safety and the support pressure they need, and lets the support be
designed, checked and reported. Every calculation is checked against a
published case, a closed-form solution or a verification case, never against
a snapshot of what the code prints today.

How to use it is explained step by step in the
[documentation](https://opengeorock.org/docs/infrablock/index.html).

---

## Download and install

Ready-to-run installers, with everything inside (no Python needed), in
[**Releases**](https://github.com/samuelsl27/OGR-InfraBlock/releases/latest):

| System | File | How to install it |
|---|---|---|
| Windows 10/11 (x64) | `OGR-InfraBlock-0.1.1-windows-x64-setup.exe` | **Recommended.** Run it and follow the wizard. |
| Windows 10/11 (x64) | `OGR-InfraBlock-0.1.1-windows-x64.msi` | The same program, for administrators who deploy it on many PCs. |
| macOS 14.4+ (Apple Silicon) | `OGR-InfraBlock-0.1.1-macos-arm64.pkg` | The macOS Installer; the app goes to Applications. |
| Debian, Ubuntu (x86_64) | `ogr-infrablock_0.1.1_amd64.deb` | `sudo apt install ./ogr-infrablock_0.1.1_amd64.deb` |
| Fedora, RHEL, openSUSE (x86_64) | `ogr-infrablock-0.1.1-1.x86_64.rpm` | `sudo dnf install ./ogr-infrablock-0.1.1-1.x86_64.rpm` |

The program goes into the menu with its icon, and `.ogrib` projects open with a
double click. On Windows the wizard asks whether to install it for all users or
only for you; the second needs no administrator rights. Use the `.exe` or the
`.msi`, not both.

**The installers are not signed.** The first time, Windows SmartScreen may say
"Windows protected your PC" (choose *More info* → *Run anyway*), and macOS may
refuse to open the package (System Settings → Privacy & Security → *Open
Anyway*).

A newer version installs over the old one. To uninstall: on Windows, *Settings →
Apps*; on Linux, `apt remove ogr-infrablock` or `dnf remove ogr-infrablock`; on
macOS, `sudo "/Applications/OGR InfraBlock.app/Contents/Resources/uninstall.sh"`.
Your projects and settings stay.

The MCP server for AI agents and the Python API are not in the installers:
install them [from the source code](#from-the-source-code). Read
[where it is reliable, and where not yet](#where-it-is-reliable-and-where-not-yet)
before relying on a result.

---

## What it is for, and what it is not for

**Use it to**

- find the largest wedges that three joint sets can free around a **tunnel,
  gallery, ramp or cavern**, or a **vertical shaft**, and which of them fall or
  slide;
- size and check the **support** that holds them: a bolt pattern, spot bolts,
  shotcrete, or the support pressure needed for a design factor of safety;
- see what **water**, a **seismic** force or the **in-situ stress** does to those
  wedges;
- cut the wedges down to what is seen on site (trace length, persistence), or
  against the **ground surface** or another plane;
- with more than three joint sets, find out **which triplet** is the critical one;
- choose the **direction of a tunnel** before driving it;
- turn scatter in the joint data into a **probability of failure** on each part
  of the perimeter;
- check a result from another program: here every step can be read.

**Do not use it for**

- failure of the **rock mass itself** (squeezing, spalling, plastic zones) or
  deformations: that needs a stress analysis;
- blocks with **more than three joint planes**, or several blocks that push on
  each other. Each wedge is computed alone;
- wedges that **rotate**: only falling, sliding and lifting are considered;
- **water flow** or a dynamic earthquake calculation. Water is a given pressure
  and the earthquake a constant force;
- support design by convergence-confinement;
- slopes: that is OGR SupraBlock.

---

## Where it is reliable, and where not yet

InfraBlock was compared with **the reference program** (a commercial program for
underground wedges, not named here by a rule of the project) in an evaluation
finished on **2026-12-24**. It covers 24 cases (the seven examples and seventeen
tutorials that come with that program), 40 intermediate steps of the tutorials
and 70 new models made for the purpose.

**In short:** the geometry of the wedges, their weight and their factor of safety
can be relied on in the situations below. Take care with **bolts that start
exactly at a corner**, **shafts with water**, the **required pressure on vertical
walls** and **long probabilistic runs**.

### How well it agrees

A *field* is one number of one wedge: a volume, a factor of safety, a force. Two
values *agree* when they differ by less than 0.1 %.

| Group | Fields compared | Agree | Where the rest comes from |
|---|---:|---:|---|
| Installed examples and tutorials | 8,508 | 97.1 % | A trace limit of 3 m that the reference exceeds (3.010 m); in-situ stress, where the reference leaves out the weight of the wedge; the place of wedges that fit in several places |
| Intermediate steps of the tutorials (40) | 5,766 | 93.7 % | The same trace limits and in-situ stress |
| Geometry (24 new models) | 203,031 | 98.6 % | The apex angle in rising tunnels; end wedges slightly larger here |
| Support (18 new models) | 27,384 | 97.8 % | Bolts that start at a corner (**a defect here**, below); sections with recesses |
| Water and seismic (16 new models) | 49,455 | 94.8 % | Joints partly under water, where the reference overestimates the water force |
| Vertical shaft (12 new models) | 29,934 | 82.8 % | The depth at which each wedge is placed (**a defect here**, below) |

In the four groups of new models, no wedge appears in one program and not in the
other. Not every difference is a defect of InfraBlock: each one was looked into,
and those that could not be explained are listed below.

**Probabilistic analysis.** Mean of the largest support pressure of each sample,
in MPa. The reference has two calculations, its probabilistic engine and its batch
table, which computes each sample apart, and they do not always agree with each
other.

| Tutorial | Samples (reference / here) | Reference, engine | Reference, table | InfraBlock | Time here |
|---|---:|---:|---:|---:|---:|
| Joint orientations | 1,000 / 1,000 | 0.01137 | 0.01133 | 0.01134 | 9 s |
| Imported joint sets, limited persistence | 1,000 / 1,000 | 0.03923 | 0.03125 | 0.03121 | 518 s |
| With bolts | 10,000 / 2,000 | 0.00623 | 0.00508 | 0.00767 | 421 s |
| Several triplets | 4,000 / 4,000 | 0.01775 | 0.01769 | 0.01737 | 383 s |

- Three of the four agree with the table within chance.
- With bolts, InfraBlock gives **23 % more** than the engine and 51 % more than the
  table. Most of it is on purpose: it looks for the worst place of the wedge
  between the bolts. About 1.7 % comes from the defect on vertical walls below.
- With the same input data in each sample, the factors of safety of the perimeter
  agree in 2,638 of 2,638 wedges in one tutorial and 2,998 of 2,998 in another.

### A published example you can repeat

The screenshots on this page are the ramp in the chapter *Structurally controlled
stability in tunnels* of Hoek's *Practical Rock Engineering*: a 7 × 6.7 m section,
an axis plunging 15° to the south, joints at 70/036, 85/144 and 55/262 (dip/dip
direction), friction 30° and no cohesion.

| Wedge | Weight, t: published | Here | FS: published | Here | FS with in-situ stress: published | Here |
|---|---:|---:|---:|---:|---:|---:|
| Roof | 44.2 | 44.2 | 0 | 0 | 1.23 | 1.23 |
| Right wall | 5.2 | 5.2 | 0.36 | 0.36 | 0.70 | 0.69 |
| Left wall | 3.6 (3.3 in its figure) | 3.3 | 0.40 | 0.40 | 0.68 | 0.68 |
| Floor | 182 | 181.9 | stable | stable | not given | stable |

The chapter does not give the unit weight of the rock; 2.7 t/m³ is used here. With
3 m, 10 t bolts at 1.5 × 1.5 m it publishes FS 1.40, 3.77 and 4.77 for roof, right
and left wall. InfraBlock gives 1.27, 3.86 and 4.77 with the pattern of the
screenshots, but the chapter does not say where its bolts start, so this is not a
check of the support.

### Known defects, and what to do meanwhile

| What happens | Effect | What to do |
|---|---|---|
| **Bolts that start exactly at a corner** of the section may not be counted | The FS comes out wrong: 1.105 instead of 1.210 in one case. It was on the safe side in the cases seen | Start the pattern a few centimetres from the corner and check that the FS does not jump |
| **Shaft with a water table:** the wedges are placed by their apex, so a long one can end up outside the shaft | Wrong water pressure and FS, too low or too high: 0.48 instead of 1.58 for one wedge, and "stable" instead of 15.9 for another | Do not use the water table with wedges that are long compared with the shaft. Give a constant pressure, worked out by hand for the depth of the wedge |
| **The required support pressure on vertical or nearly vertical faces** can come out far too large because of a rounding error | Up to 17 times too much. It never asks for too little and does not change the FS. In a probabilistic run a few samples can dominate the maximum: 0.230 MPa where the reference does not go over 0.014 | Apply a smaller pressure and read the FS it gives. In the probability view, look at a percentile below 100 as well |
| **The statistics dialogs of bolts, shotcrete and in-situ stress open only once** per window. After that, none of the three opens, and there is no message | The distributions cannot be finished | Save, close the project window and open it again for each dialog, or use `probabilistic_set` from Python |
| **Probabilistic analysis with variable persistence is slow** | 1,000 samples took about 9 minutes in one tutorial. The reference takes seconds | Try 100 to 200 samples first and leave the full run for the end. "Cancel" works |

**Differences not explained yet**

- One wall wedge with bolts, in a T-shaped section: FS 4.478 in one program and
  4.829 in the other.
- Two wedges in shafts with water that do not follow the rule found for the others.
- Three models in which the bolts lift the wedge: the two programs give different
  modes of failure, falling and sliding, and which one is right has not been
  checked.

**Not there yet:** a project template for the intersection of galleries, an axis
that rises (the plunge goes from 0° to 90°; turn the trend by 180° and draw the
section mirrored), scaling, rotating or mirroring the section, choosing the axes and
the legend of the charts, charts with every wedge of several segments, repeating a
random-seed run, and the samples of each case in the batch and spreadsheet results.
In the combination analyzer, sorting by factor of safety puts the worst wedge
**last** until the order is changed to ascending.

### Fixed on 2026-12-24

- **The window froze** in long probabilistic calculations. It now keeps answering.
- **The Fisher K changed by itself** when *Input Data* was accepted (from 78 to
  1.08 in one case). **Check the K of every joint set in probabilistic projects
  saved before this date**: the file may hold a wrong value. Compare it with your
  original data, correct it and compute again.
- **The MCP server hung or stopped** at times after many long calculations, because
  of the threads of a library it uses. With the fix, 10 out of 10 runs of 110
  calculations in a row finished well; before, 3 out of 10 hung.

### Limits of the evaluation

- It compares two programs. Agreement does not prove that both are right; the
  [external references](#validation) below cover part of that.
- The reference program was driven by commands, not followed by hand step by step.
- Part of the cases were followed in the real window without showing it, with
  simulated mouse and keyboard, so how it feels to use was judged only in part.
- The tutorial with bolts was computed with 2,000 of its 10,000 samples, and some
  cases with fewer.
- Three of the five automatic sweeps over the commands of the window were cut short
  by time.
- Six new support models with a rising axis were not compared.
- In the tutorial with imported joint sets, the sample-by-sample comparison covers
  84 samples. The 584 factors of safety agree, but half of the volumes and a third
  of the pressures do not (up to 10 % in the pressure). The persistence of each
  sample had to be estimated, so this does not say which program is right.

As the licence says, **there is no warranty**. Check the
results with an independent calculation before basing a design on them. A project
is signed by a person, not by a program.

---

## What OGR InfraBlock does

### The excavation

- **Section** drawn with the mouse, typed in a coordinate table, built from a
  template (circular, horseshoe, D-shaped) or imported from **DXF**; vertices
  added, moved and deleted with grid, snaps and a command line; the section is
  checked, cleaned up and simplified, and exported back to DXF.
- **Tracing**: an image placed at scale, and rotated, by two known points, and
  the polylines of a DXF as guides that points snap to.
- **Axis** of any trend and plunge, always at hand in the side panel, or a
  **vertical shaft**; tunnel of infinite or **finite length**.
- **Ground surface** and **truncation surfaces** that cut the perimeter wedges,
  **end truncation planes** that cut the end wedges and a **ground plane over a
  shaft**.
- Unit weights of rock and water, **pseudo-static seismic** force given in
  several ways, a **minimum wedge size**, the **design factor of safety** and
  **Eurocode 7** partial factors (DA1-C1, DA1-C2, DA2, DA3) or a user-defined
  design standard.

### Joints

- A table of joint sets (dip, dip direction, property) with a live
  **stereonet** of the joints and the tunnel axis.
- **Joint properties**: Mohr-Coulomb, Barton-Bandis and power-curve strength,
  waviness, continuity (infinite, persistence or trace length) and water.
- With more than three sets, the triplet to analyse is chosen from a counter
  that runs through them all, and the **combination analyzer** computes every
  triplet and ranks them.
- **Import** of sets or individual planes from a stereonet program's data or
  a CSV table, with Fisher statistics of each set.
- **Import of properties**: the joint, bolt and shotcrete properties of
  another project, with their distributions.

<img src="docs/images/input-data-en.png" alt="Input Data dialog, Joint Orientations tab: a table with the joints 70/36, 85/144 and 55/262 and their property, the joint combination below and the stereonet on the right" width="820">

*The joints of the example in "Input Data".*

<img src="docs/images/combinations-en.png" alt="Combination analyzer: a table of wedges sorted by required pressure, with the joints, factor of safety, weight, volume and apex height of each, and the stereonet of the selected triplet" width="820">

*The combination analyzer. The published example has three sets; a fourth one, 30/090, was added here only to show it.*

### Wedges

- The **maximum wedge** of each joint code (000–111): up to six **perimeter
  wedges** and one at each **end** of the tunnel, named by their place (roof,
  floor, upper and lower walls, near and far end).
- For each wedge: **factor of safety**, failure **mode** (falling, sliding on
  one joint or on the intersection of two, unconditionally stable), sliding
  direction, volume, weight, apex height and angle, exposed area, the area,
  persistence and trace of each joint face, the normal, water and shear forces
  and the **support pressure needed** for the design factor of safety.
- **Scaling** of the wedges to what is seen in the field (trace length or
  persistence of each joint, volume, weight, exposed area, apex height, length
  along the axis), for all wedges or one; **filters** of failure modes and of
  joint codes.

<img src="docs/images/wedges-multi-en.png" alt="Six panels, one per wedge, each with the tunnel, the wedge and, below, its weight, required support pressure and failure mode; the factor of safety is in the title of each panel" width="820">

*One panel per wedge. With the bolts, the roof wedge goes from FS 0 to 1.27.*

### Water and in-situ stress

- **Water pressure** on the joints: constant, from the elevation of a water
  table, from the ground or a truncation surface used as a piezometric line,
  or from a **pressure grid** interpolated by seven methods (thin-plate spline,
  local thin-plate spline, Chugh, modified Chugh, Delaunay, inverse distance,
  linear by elevation); in a shaft, from the depth of the water table over the
  roof face; optional zero pressure on the excavation boundary.
- **In-situ stress**: a constant or gravitational field, not necessarily aligned
  with the axis, solved around the section by a **2D boundary element method in
  complete plane strain** (in-plane and antiplane shear; Crouch & Starfield
  1983, Brady & Bray 1978), sampled on the triangles of each joint face. The
  normal force adds to the active force and the factor of safety is the
  greater of the values with and without the stresses, because a wedge that
  moves loses that clamping (Hoek & Brown 1980).

<img src="docs/images/field-stress-en.png" alt="In-situ stress dialog: constant field with principal stresses of 30, 21 and 15 t/m² and their directions, gravitational field disabled, and the advanced options" width="380">

*The stress field of the published example. With it, the roof wedge goes from FS 0 to 1.23.*

### Support

- Two **designers**: the perimeter one (the section with the outline of each
  wedge) and the end one (the face with the end wedges).
- **Bolt patterns** between two points of the boundary (normal to it, by local
  trend and plunge, by angle or radial from a drilling point; in-plane and
  out-of-plane spacing, offset), **spot bolts** moved with handles in 3D,
  **shotcrete** layers and **support pressures**, on the perimeter and on the
  ends.
- **Seven bolt types**: simple bolt force, mechanically anchored, grouted
  dowel, cable bolt, split set, swellex and user-defined, with their capacity
  where they cross each wedge, cosine efficiency and optional shear.
- The maximum apex height as a guide for the bolt length, and the
  information of each bolt (where it crosses, how much it carries).

<img src="docs/images/support-perimeter-en.png" alt="Section of the ramp on a grid with the outline of the roof, wall and floor wedges, and the bolts drawn in blue around the walls and the arch" width="820">

*The perimeter support designer. The side panel gives the FS of each wedge with and without support.*

### Views

Section, **stereonet**, **3D in four panels** (plan, perspective, front and
side), one perspective **per wedge**, the end wedges, the two support
designers, the tunnel axis plot, the probability view and the report, all in
one selector. Wedge and bolt visibility, a slider that moves the wedges out of
the rock, animation, **measurement** of lengths and angles in 3D, **contours**
over the joint faces and annotation tools.

<img src="docs/images/stereonet-en.png" alt="Stereonet with the great circles and poles of the joints 70/036, 85/144 and 55/262 and the tunnel axis at 180/15, next to the table where they are edited" width="820">

*The three joint sets of the example and the axis of the ramp.*

### Probabilistic analysis

Joint orientations (Fisher or by dip and dip direction), joint strength,
continuity and support capacity as **random variables**; Latin hypercube or
Monte Carlo sampling with a fixed or random seed and correlation of strength
parameters. Results **per segment of the perimeter** at a chosen percentile
(maximum support pressure, depth and weight, minimum factor of safety,
**probability of failure**), drawn as bars normal to the boundary; probability
of failure of the end wedges, mean wedges, histograms, cumulative curves and
scatter plots with distribution fitting, data export and a deterministic
model built from a chosen sample.

<img src="docs/images/probability-view-en.png" alt="Probability view: bars normal to the outline of the section with the maximum support pressure of each segment, longest on the arch; above, the probability of failure of the near end, 0.990, and the far end, 0.590" width="820">

*Maximum support pressure of each segment with 400 samples. The scatter of the joints takes the ± ranges of the published example as standard deviations, which is our reading. Few samples: this is a picture of the view, not a result to use.*

<img src="docs/images/histogram-en.png" alt="Histogram of the weight of the wedges in one segment of the crown: most are under 60 t, with a tail up to 262 t; mean 28.8 t" width="820">

*Weight of the wedges that reach one segment of the crown in the same run.*

### Tunnel orientation

A sweep of the axis over trend and plunge for the current triplet or all of
them, listing the orientations that give the critical value of a quantity
(number of wedges by mode, minimum factor of safety, volume, weight, area,
maximum pressure for the design factor of safety), and the **tunnel axis
plot**: that quantity against trend and plunge as contours, 3D bars or a
curve, with the current axis marked and draggable and **user data** defined
as expressions.

<img src="docs/images/tunnel-axis-plot-en.png" alt="Coloured contours of the support pressure against trend (0 to 360°) and plunge (0 to 45°), with dashed lines at the current axis, 180° and 15°" width="820">

*370 orientations of the ramp, with its bolts in place: the pressure needed for FS 1.5 goes from 0.03 to 7.65 t/m² depending on the direction.*

### Report and export

A **report** in the program's language and the project's units: project
summary, general data, seismic, scaling, joints and properties, bolts,
shotcrete, perimeter and end support and the wedge table with the fields
chosen, plus views as images. Saved as self-contained HTML, **PDF** or text,
printed, copied or opened in the browser. Also: the wedge table to CSV, the
whole project as a spreadsheet workbook (`.xlsx`), the 3D geometry
(excavation, surfaces, wedges, bolts) to **3D DXF** in local or global
coordinates, and a JSON exchange file for the other programs of the suite.

<img src="docs/images/report-en.png" alt="Report with the project summary, the lowest factor of safety, the largest required pressure and the general data, and the report buttons in the side panel" width="820">

*The report, inside the window.*

### And also

**Spanish / English** interface, light and dark themes, **undo and redo**
with a history to jump through, a command search that reaches every action,
six unit systems (metric with MPa, kPa or tonnes; imperial with tons, ksf or
psf), a project file `.ogrib` in plain JSON that keeps the results, and every
older format version still opening.

### From Python, from an AI agent, in batches

Every operation of the window is an operation of a **Python API without a
window** (107 operations, values in kN, kPa, m, kN/m³ and degrees):

```python
from ogr_infrablock.client import Api

api = Api(language="en")                         # or "es"
p = api.project_new()["project_id"]              # the default project
api.section_template(p, kind="horseshoe")
api.excavation_set(p, trend=30.0, plunge=0.0)
api.joints_set(p, joints=[
    {"dip": 60.0, "dip_direction": 30.0, "property": "p1"},
    {"dip": 60.0, "dip_direction": 150.0, "property": "p1"},
    {"dip": 55.0, "dip_direction": 270.0, "property": "p1"},
])
for w in api.wedges_get(p)["wedges"]["wedges"]:
    print(f'{w["name"]:>12} [{w["number"]}]  FS {w["fs"]:7.3f}  {w["weight"]:8.1f} kN  {w["mode"]}')
api.project_save(p, path="tunnel.ogrib")
print(api.help("automation_run"))                # every operation documents itself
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

The **MCP server** (the `[mcp]` extra) gives an AI agent one tool per
operation over stdio. If the program's window is open, the agent works on
*its* projects: the user sees every edit and can undo it. The agent reads files
from any folder but writes them only inside the working folder (`--workdir`);
a batch and an automation write next to their projects and sheet, so those go
inside it too. A cancel from the agent never stops a calculation the user
started, and the agent's calls wait while the user computes.

```bash
ogr-infrablock-mcp --workdir C:\path\to\projects --language en
# --no-window: never act on an open window;  --log-file: log to a file
```

**File → Batch Compute...** computes a queue of projects and writes a results
workbook for each. **Analysis → Automate from Spreadsheet...** computes one
case per row of a sheet: the user picks which data vary by column (any path
of the model), and gets the results, optionally each case saved as a project,
and a log of errors by cell. The same operations exist in the API
(`batch_run`, `automation_template`, `automation_run`).

---

## Validation

### Each calculation against an external reference

The tests check numbers against **published cases, closed-form solutions and
identities**, never against a snapshot of the program's own output: a
snapshot locks in whatever bug may be there. The behaviour reference is a
commercial underground-wedge program whose tutorials and theory manual are
read but not published or named (a rule of the project); their numbers are
transcribed into the tests with their source.

| What | Reference | Result |
|---|---|---|
| Perimeter and end wedges: geometry, forces, FS, mode, pressure | quick-start tutorial of the reference program, every field of every wedge | wedges 1, 3, 6, 8 to 1e-9; 9 and 10 to 1e-4 (in that section and with those joints) |
| Ten joint triplets with end wedges | a second tutorial of the reference program | all within tolerance |
| End wedges in sections with recesses | two intersecting tunnels and the twenty end wedges of the tutorial of tunnel orientations (stepped floor) | area, volume and apex height at least the reference's and within 1e-3 (the reference stays up to 3e-4 below the exact triangle); FS to 1e-3 |
| Largest end-wedge triangle | brute-force enumeration of every contact, random sections with recesses | 1e-6 |
| Wedge solids | worked examples of the theory manual (§7, §9), flat roof, symmetries | analytic |
| Truncation by surfaces and planes | two tutorials (weights 4.082, 3.341, 2.157, 0.719, 0.538 MN) | within half a unit of the last published digit |
| Truncated cone of a plane | 1 − (1 − d/h)³ | 1e-12 |
| Water force on a joint face | closed-form integral γw·A·(a/3 − h/6) | 1.3e-5 |
| Water: shaft with a water table | a tutorial, every number of its three result screens | within half a unit of the last digit |
| Pressure-grid interpolation | linear field in six methods; thin-plate spline | 1e-9; 1e-12 |
| Boundary element stresses | Kirsch (1898), circular hole, with in-plane and antiplane shear | < 2 % from 1.01 radii (0.5 % with 200 elements); traction-free boundary to 1e-9 |
| FS with in-situ stress | theory manual §9 (σn = 150, FS 0.46); a tutorial: 1.337, 0.729, 0.746, 1.166 | 1e-9; tutorial within 0.005 (its table says 1.165) |
| Bolts and shotcrete | theory manual §7 (FS 0.933); the twelve FS of a support tutorial; the forces of one bolt | as published |
| Scaling | homothety ×0.5, ×0.25, ×0.125; a scaling tutorial in four steps | 1e-12; weights and FS within 1 % |
| Probabilistic | a tutorial with 1000 samples: segment 9 mean 11.339 kPa vs 11.29 | 0.4 standard errors (standard deviation +7.2 %) |
| Tunnel orientation | a tutorial: maximum pressure of ten triplets; its 14 rows of minimum FS | within 0.0005 MPa; the same 14 rows |
| Report, CSV and 3D DXF | the reference's text of every cell; its batch volumes | equal; volumes to 1e-9 |
| API, window, MCP and batch | the same project computed by the four routes | identical |
| Automation | a tutorial redone from a sheet (water table from 0 to 90 m) | water forces within half a unit of the third decimal |
| Project format | one sample file of each of the 18 format versions | all open |

The tests that read the reference program's own example files are skipped,
saying why, where those private files are not present; the numbers
transcribed into `tests/_reference.py` run everywhere.

## From the source code

Python **3.11 or newer** and **git**. The shared core `ogr-coreblock` is
installed from its GitHub repository at the tag that `pyproject.toml` pins
(today `v0.1.31`). The repositories are public: no account is needed.

```bash
git clone https://github.com/samuelsl27/OGR-InfraBlock.git
cd OGR-InfraBlock
python -m venv .venv
.venv/bin/python -m pip install -e ".[mcp]"        # Windows: .venv\Scripts\python
.venv/bin/python -m ogr_infrablock                 # the window (optionally: project.ogrib …)
.venv/bin/ogr-infrablock-mcp                       # the MCP server
```

What it brings: **OGR CoreBlock** (`ogr-coreblock`, the core shared with the
rock-slope program: block geometry, kinematics, joint strength, factor of
safety, bolts, stereonet, statistics, the 3D block widget), **OGR GUI**
(`ogr-gui`, the suite's common look), PySide6, VTK (pyvista), NumPy, SciPy and
matplotlib. It does not depend on `ogr-core`.

---

## Tests

```bash
QT_QPA_PLATFORM=offscreen python tests/_runner.py
```

In PowerShell: `$env:QT_QPA_PLATFORM='offscreen'; .venv\Scripts\python tests\_runner.py`.

- The project uses **its own runner** (OGR CoreBlock's
  `ogr_coreblock.testing.runner`, set up by `tests/_runner.py`): **pytest is not
  needed**. Test files are `tests/test_<area>.py` with argument-less `test_*`
  functions.
- `QT_QPA_PLATFORM=offscreen` is needed because the interface tests build real
  Qt windows, 3D views included, that never reach a screen.
- It runs in parallel by default (half the logical processors), in series
  every 100 commits (`--serial`, `--parallel`, `-j N`); the timing tests
  (`TIMED`) run at the end, on their own.
- Each run starts with `tree:` and `shared:` and **refuses** (exit code 2) if
  the installed core is not the version `pyproject.toml` pins.
  `--dev-core` with `PYTHONPATH` pointing at an OGR-CoreBlock tree tests an
  unreleased change of the core; it says `DEV CORE` and is never evidence for
  a version.
- The 21 timing tests compare wall time with limits set on the development PC;
  on a heavily loaded machine the tightest ones can fail.
- Preferences go to a folder of the run (`OGR_SETTINGS_DIR`), and every test
  puts back what it changes: language, theme, settings, seeds, caches.

Besides the numbers, the suite enforces the project's rules: every visible
text goes through `tr()` with its Spanish entry (and no key is left over),
every action is reachable from a menu and from the command search, every
Python file carries its SPDX licence header, and no versioned file names the
reference program or its company.

**Last full run (2026-12-25): all 1615 tests pass.** Four of them need files that are
not published; in a copy without them they are skipped. The tests are in 187 files,
about 38,000 lines for about 54,000 of program. That run, in parallel, took about 5
minutes on the development PC; in series it takes about 17.

---

## Layout

| Path | Contents |
|---|---|
| `ogr_infrablock/core/section/` | Excavation section and boundary surfaces (specs 002, 006) |
| `ogr_infrablock/core/excavation/` | Axis, length, tunnel or shaft, seismic, design standard (spec 003) |
| `ogr_infrablock/core/joints/` | Joints, properties, combinations, import (spec 004) |
| `ogr_infrablock/core/wedges/` | Perimeter and end wedges, scaling and filters (specs 005, 010) |
| `ogr_infrablock/core/water/` | Water pressure and its grid (spec 007) |
| `ogr_infrablock/core/stress/` | In-situ stress by 2D boundary elements (spec 008) |
| `ogr_infrablock/core/support/` | Bolts, shotcrete and pressures (spec 009) |
| `ogr_infrablock/core/views/` | The model of the views and annotations (spec 011) |
| `ogr_infrablock/core/probabilistic/` | Sampling and results per segment (spec 012) |
| `ogr_infrablock/core/orientation/` | Axis sweep, data and user expressions (spec 013) |
| `ogr_infrablock/core/report/` | Project summary, report settings, `.xlsx` writer (spec 014) |
| `ogr_infrablock/core/automation/` | Variables of the spreadsheet automation (spec 015) |
| `ogr_infrablock/core/project/` | Project model, `.ogrib` file, undo, the host of the analyses (spec 001) |
| `ogr_infrablock/api/` | Named operations without a window, their catalogue, batch and automation, and the program as OGR-CoreBlock's automation sees it (spec 015) |
| `ogr_infrablock/client.py` | The API from Python with translated messages |
| `ogr_infrablock/mcp_server/` | MCP server (OGR-CoreBlock's): one tool per operation, its guide and its own tools |
| `ogr_infrablock/gui/` | PySide6 window, dialogs and views; `actions.py` is the table of every action and menu |
| `ogr_infrablock/i18n/` | Spanish dictionaries and the translator, without Qt |
| `packaging/` | Installers: PyInstaller, Inno Setup, WiX, macOS `.pkg`, `.deb` and `.rpm` (spec 016) |
| `tests/` | One file per area, helpers, a sample of each project format version |
| `spec/` | Constitution and the specifications, done ones in `spec/completed/` |

Layers go one way: `core → api → {gui, mcp_server, client}`; the core imports
neither Qt nor VTK. What is the same in a slope and in a tunnel is not written
here: it belongs to OGR CoreBlock.

---

## How it is built

Spec-driven development
([hello-sdd](https://github.com/mouredev/hello-sdd)), like the rest of the
suite: every feature is a written specification with requirements in EARS
form, a plan, small tasks with tests first, and a validation report that maps
each requirement to its test. Each phase waits for the owner's approval.

| Spec | What | Done |
|---|---|---|
| 001 | Window, `.ogrib` project and skeleton | 2026-12-08 |
| 002 | Excavation section | 2026-12-08 |
| 003 | Axis and analysis mode | 2026-12-08 |
| 004 | Joints and combinations | 2026-12-08 |
| 005 | Perimeter and end wedges | 2026-12-08 |
| 006 | Ground surfaces and truncation | 2026-12-08 |
| 007 | Water | 2026-12-08 |
| 008 | In-situ stress | 2026-12-09 |
| 009 | Perimeter and end support | 2026-12-09 |
| 010 | Scaling and filters | 2026-12-09 |
| 011 | Views | 2026-12-11 |
| 012 | Probabilistic analysis | 2026-12-11 |
| 013 | Tunnel orientation | 2026-12-11 |
| 014 | Report and export | 2026-12-12 |
| 015 | API, MCP, batch and automation | 2026-12-12 |
| 016 | First version (0.1.0) with installers for Windows, macOS and Linux | 2026-12-25 |

The specifications are in Spanish, in [`spec/completed/`](spec/completed/).

---

## The suite

OGR InfraBlock belongs to the **Block** family of OpenGeoRock:

| Program | Scope |
|---|---|
| OGR CoreBlock | Shared core of the rock-block programs |
| OGR SupraBlock | Rock slopes: planar, wedge and toppling failure |
| **OGR InfraBlock** | Wedges around underground excavations |

The rest of the suite: OGR Slip2D (2D slope stability, finite-element seepage
and probabilistic analysis), OGR Data (material properties), OGR FEM2D (2D
elastoplastic finite elements), and OGR Slip3D and OGR FEM3D, planned.

---

## Contributing

Read [`AGENTS.md`](AGENTS.md) (in Spanish) before changing anything: stack,
commands, the ten rules, the workflow and what not to do; and the
constitution in [`spec/constitution/`](spec/constitution/). The first rule
matters most: **numerical work is validated against something external**,
never against a snapshot of the current output. The most valuable
contribution is a validation case: an underground wedge whose factor of
safety you know from a publication, another program or a hand calculation.

AI-assisted code is accepted by the same standard as everything else: if you
cannot explain why a line is there, do not submit it.

---

## Licence

**GNU Affero General Public License v3.0 or later** (AGPL-3.0-or-later). The
full text is in [`LICENSE`](LICENSE).

In practice:

- You may use OGR InfraBlock freely, **including for professional engineering
  work**, and bill that work without paying or publishing anything.
- If you **modify** it and let others use your version **remotely over a
  network** (a web service or SaaS), you must offer them the source of your
  version.
- **There is no warranty of any kind.** Results must be checked against
  independent calculations before anything is based on them.

Every Python file carries its SPDX identifier, and a test fails if any is
missing.

---

## Team

**Samuel Sáez López**: author, copyright holder and maintainer. Mining
engineer and PhD candidate at the **Universidad Politécnica de Cartagena
(UPCT)**, in the *Technology and Modelling in Civil, Mining and Environmental
Engineering* programme.

**Prof. Emilio Trigueros Tornero**: academic supervisor of the doctoral
research at UPCT and collaborator in the scientific direction of the project.

Collaborators: **Universidad Politécnica de Cartagena** (academic framework)
and **IMGA S.L.P.**, Ingeniería Minera, Geológica y Ambiental (professional
collaborator).

---

## Citing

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
