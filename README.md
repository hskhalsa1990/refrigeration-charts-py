> **Fork notice.** A modified version of [CoolPlot](https://github.com/CoolProp/CoolPlot) by Jorrit Wronski and the CoolProp developers (MIT license; the original copyright notice is kept in `LICENSE`). Added here: 3-D property diagrams and a circuit model, the `coolplot` command, a Streamlit web app, data science helpers, examples in many languages, and a flat file layout.

CoolPlot
========

Property diagrams and psychrometric charts for engineering
thermodynamics, with [CoolProp] as the source of every property:
log(p)-h, T-s, h-s, p-s, p-rho, T-rho and p-T diagrams for pure fluids
and refrigerant blends, cycles drawn on top of them, and psychrometric
charts for humid air.

![A log(p)-h chart of propane with a heat pump cycle](docs--_static--R290_ph.png)

```python
from coolplot import PropertyDiagram
from coolplot.thermo.cycles import simple_compression

diagram = PropertyDiagram("R290", "ph", units="engineering", tp_limits="ACHP")
diagram.set_default_lines(labels=True)
diagram.add_cycle(simple_compression("R290", T_evap_C=-5, T_cond_C=45, dT_sh_K=5))
diagram.save("R290_ph.png")           # or .pdf, .svg; show() opens a window
```

Cycles can be given state by state in the chart's units, by two
properties or by the process that leads to a state:

```python
diagram.add_cycle("Heat pump", [
    {"p": 3.0, "T": 0.0},                               # 1 compressor inlet, bar and deg C
    {"p": 15.0, "via": "compression", "eta_is": 0.7},   # 2 compressor outlet
    {"p": 15.0, "Q": 0.0},                              # 3 condenser outlet
    {"p": 3.0, "via": "isenthalpic"},                   # 4 after the valve
])
```

What else it does:

* Isoline labels sit at the edges of the chart, as on printed charts,
  and keep clear of the cycles.
* Blends: the dome from CoolProp's phase envelope, the temperature glide
  inside it, a chart in seconds.
* Units: SI, kPa and kJ, deg C and bar, or inch-pound; a change of units
  costs no new calculation.
* Output: PNG and PDF through matplotlib (fonts embedded, texts kept as
  text, several charts per file), SVG with no dependencies, plotly
  figures and HTML pages, live charts in a web page.
* Interactive: zoom, hover and dragging of cycle states in matplotlib
  and in a web page; only what changed is recomputed and redrawn;
  lines can be computed in the background.

3D diagrams, circuit models and data science (author: H. S. Khalsa):
the saturation dome in T-s-p, T-h-p or T-v-p, property surfaces, a 3D model
of a heat pump circuit, COP surfaces and rotating GIFs
(`python -m coolplot.diagram3d R290 --out figures`), plus datasets and
machine-learning surrogates (`pip install "coolplot[datascience]"`). Examples
in Python, a Jupyter notebook and C, C++, JavaScript, TypeScript, Java,
HTML5/Bootstrap and Perl are in `examples/`; see `docs/how_to/diagram_3d.md`.

The documentation (getting started, tutorials, how-to pages, the API
reference and a gallery of the examples) is built from `docs/` and
published on Read the Docs; `make docs` builds it locally.

The code was forked from the main [CoolProp repository] at v6.3.0 with
its history preserved, hence the old commits. Version 0.2 replaced the
legacy API (`from CoolPlot.Plot import PropertyPlot`); the upgrade guide
in the documentation gives the equivalents, and `pip install "coolplot<0.2"`
keeps the last legacy release. From 1.0 to 2.0 the public API is stable.

Author: H. S. Khalsa. Original code by Jorrit Wronski and the CoolProp developers.

Pull requests are encouraged!


Installation
------------

The project gets published on [PyPi] as `coolplot` and you can install it
using pip

```bash
pip install coolplot                # core, includes the SVG backend
pip install "coolplot[matplotlib]"  # with the matplotlib backend
```


License
-------

This Python package is released under the terms of the MIT license. 


Quick start for the 3-D charts, the command line and the web app:

```
coolplot R290 3D:pvT --kind all -o r290.png          # six kinds of 3-D chart
coolplot R290 3D:phT --model simple_compression --evap -5 --cond 45 -o hp3d.html
coolplot R290 3D:pvT -o r290.json                    # data for JavaScript, Julia, R, MATLAB
python -m coolplot.diagram3d R290 --out figures      # dome, surfaces, circuit, COP surface
python examples/extra_diagrams.py --kind 2d          # extra 2D charts as one PDF
streamlit run streamlit_app.py                       # the web app
```

See `docs/how_to/command_line.md` and `docs/how_to/diagram_3d.md`.

## Diagrams

How the `coolplot` command turns input into charts and tables:

![The coolplot command: from input to output](diagram_workflow.svg)

How the packages are layered, each one using only the ones below it:

![The packages of CoolPlot](diagram_packages.svg)

The six kinds of 3-D chart, chosen with `--kind`:

![The six kinds of 3-D chart](diagram_3d_kinds.svg)

One data file for many languages, and where the web app and the network fit in:

![One JSON file drawn from JavaScript, Julia, R and MATLAB](diagram_languages.svg)

The three cycle models (`--model`), with the numbers of their states:

![simple_compression: plant and log p-h chart](diagram_vapour_compression.svg)

![rankine: plant and T-s chart](diagram_rankine.svg)

![two_stage with a flash tank](diagram_two_stage.svg)

## Gallery: 3-D charts of the demo fluid

Drawn with `coolplot demo 3D:pvT --kind all -o gallery_pvT.png` and `coolplot demo 3D:<preset> -o gallery_<preset>.png`.
The demo fluid is a van der Waals model that needs no CoolProp; it has the shape of a real fluid, not its numbers.

![The six kinds of 3-D chart and four more diagrams, drawn from the demo fluid](gallery_overview.jpg)

The p-v-T diagram in six kinds:

| Surface | Wireframe | Contour |
|---|---|---|
| ![surface](gallery_pvT_surface.png) | ![wireframe](gallery_pvT_wireframe.png) | ![contour](gallery_pvT_contour.png) |
| **Isolines** | **Scatter** | **Dome** |
| ![isolines](gallery_pvT_isolines.png) | ![scatter](gallery_pvT_scatter.png) | ![dome](gallery_pvT_dome.png) |

Four more 3-D diagrams:

| T-s-p | p-h-T | T-s-h | h-s-p |
|---|---|---|---|
| ![Tsp](gallery_Tsp.png) | ![phT](gallery_phT.png) | ![Tsh](gallery_Tsh.png) | ![hsp](gallery_hsp.png) |

The same p-v-T chart as an animation (`coolplot demo 3D:pvT -o gallery_pvT_turntable.gif`):

![The p-v-T surface of the demo fluid, turning](gallery_pvT_turntable.gif)

## Flat layout

All files of this repository are in one folder, so it can be uploaded from a phone. A flat name is the path with "/" written as "--" (and a leading "." as "dot-"): `src--coolplot--cli.py` is `src/coolplot/cli.py`. `python restore_tree.py` writes the normal folder tree (src/, tests/, docs/, .github/ ...) into ./CoolPlot; see the top of that file. Links between the Markdown files work only in the restored tree.


  [CoolProp]: https://coolprop.org/
  [CoolProp repository]: https://github.com/CoolProp/CoolProp
  [PyPi]: https://pypi.org/project/CoolPlot/

