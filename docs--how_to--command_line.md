# The command line

CoolPlot installs a `coolplot` command (also `python -m coolplot`). It
draws a property diagram into one or more files; the extension chooses
the format (png, svg, pdf, html, ...).

```
coolplot R290 ph -o chart.png
coolplot Water Ts -o steam.pdf -o steam.svg --units SI --title "Water"
```

`coolplot --list` shows the diagrams, 3-D kinds, cycle models, units and
file formats that can be asked for, and `coolplot --version` the version.

## With a cycle

From a CSV file with one row per state, in the chart's units (see
[Cycles](cycles.md)):

```
coolplot R290 ph --csv states.csv --name "Heat pump" -o hp.png --summary
```

From a cycle model:

```
coolplot R290 ph --model simple_compression --evap -5 --cond 45 -o hp.png --summary
coolplot R290 ph --model two_stage --evap -30 --cond 45 --intermediate economizer -o two.png
coolplot Water Ts --model rankine --p-high 40 --p-low 0.1 --t-live 400 -o rankine.png --summary
```

`--save-csv states.csv` writes the states of a model cycle in the format
that `--csv` reads, so a ready-made cycle can be edited and drawn again.

`--summary` prints the results (for a model: COP, work, heat) and the
states as text tables; `--markdown` prints them as Markdown. Pressures
of `--p-high` and `--p-low` are in bar. `coolplot --help` lists every
option.

## 3-D diagrams

A diagram name that starts with `3D:` followed by three of the letters
T, p, h, s, v draws the surface of the fluid in three dimensions: the
single-phase surface over a grid of temperature and pressure, the
saturated liquid and vapour lines of the dome, and the critical point.

```
coolplot R290 3D:pvT -o pvt.png
coolplot Water 3D:Tsp -o tsp.png -o tsp.svg --title "Water"
coolplot CO2 3D:phT -o co2.pdf
```

The letters are the x, y and z axes. Pressure and specific volume are
drawn as log10 because they span decades. Units are deg C, bar, kJ/kg,
kJ/(kg K) and m3/kg.

A cycle, from `--model` or `--csv`, is drawn into the 3-D diagram as a
line through its states with the state numbers beside the points. A cycle
model keeps its branches (a two-stage cycle is drawn as its loops), a CSV
cycle is one closed line in the order of the rows. `--summary` prints the results as for a
2-D chart:

```
coolplot R290 3D:pvT --model simple_compression --evap -5 --cond 45 -o hp3d.png --summary
coolplot R290 3D:phT --csv states.csv -o hp3d.svg
```

## Turn it with a finger: HTML

An output file ending in `.html` gives an interactive page of the 3-D
diagram: it turns, zooms and shows the legend, in a phone browser too, and
works offline because the page carries plotly.js (about 4 MB). It needs
plotly (`pip install plotly`).

```
coolplot R290 3D:pvT --model simple_compression --evap -5 --cond 45 -o hp3d.html
```

From Python:
`coolplot.surface3d.save_surface_3d("out.png", "R290", "pvT", cycles=[("hp", dict(cycle.states))])`.

## Kinds of 3-D chart

`--kind` chooses how the surface is drawn. Every kind also shows the
saturated liquid and vapour lines, the critical point and a cycle, if given.

| kind | what it shows |
|------|---------------|
| `surface` (default) | the single-phase surface and the two-phase region as a second surface |
| `wireframe` | both surfaces as a grid of lines |
| `contour` | the surface with contour lines projected on the floor |
| `isolines` | isotherms and isobars as lines |
| `scatter` | the states as a cloud of points, coloured by height |
| `dome` | the two-phase region only, from saturated liquid to saturated vapour |

`--kind all` writes one file per kind: `-o r290.png` gives `r290_surface.png`,
`r290_wireframe.png`, `r290_contour.png`, `r290_isolines.png`,
`r290_scatter.png` and `r290_dome.png`.

```
coolplot R290 3D:pvT --kind all -o r290.png
coolplot Water 3D:Tsp --kind isolines -o water_iso.html
```

`3D:all` draws the five presets (`pvT`, `Tsp`, `phT`, `Tsh`, `hsp`) in one go. With
`--kind all` as well, one command makes all 30 charts of a fluid:
`coolplot R290 3D:all --kind all -o r290.png` writes `r290_pvT_surface.png`,
`r290_pvT_dome.png`, ... `r290_hsp_dome.png`. A `.json` output is written once per preset.

## An animation: a GIF that turns

An output file ending in `.gif` is an animation of the diagram turning once
around, 36 frames, about 1 MB; it needs only matplotlib. Any kind, cycle and
fluid work, and `--dpi` sets the size (60 by default). It can be shared as it is,
for example in a message.

```
coolplot R290 3D:pvT --kind dome -o dome.gif
coolplot demo 3D:Tsp -o turn.gif
```

## Data for other languages

An output file ending in `.json` holds the arrays of the diagram (surface,
two-phase dome, saturation lines, critical point and cycle). The folder
`examples/other_languages` draws it in 3-D from JavaScript (Node), Julia, R and
MATLAB or Octave:

```
coolplot R290 3D:pvT --model simple_compression --evap -5 --cond 45 -o r290.json
node examples/other_languages/plot3d.js r290.json r290.html
Rscript examples/other_languages/plot3d.R r290.json r290_r.html
julia examples/other_languages/plot3d.jl r290.json r290_jl.html
```

## A neural network instead of CoolProp

`--surrogate 400` (3-D only) trains a small TensorFlow network on CoolProp's
single-phase states, draws the surface from the network and prints how far it
is from CoolProp. It is an approximation: it is least exact near the critical
point and in the liquid. Needs `pip install tensorflow`.

```
coolplot R290 3D:Tsp --surrogate 400 -o network.png
```

## The web app

```
pip install "coolplot[app]"
streamlit run streamlit_app.py
```

The app draws 2-D charts and turnable 3-D diagrams of every kind of fluid,
with a cycle model and its results, and can draw the TensorFlow surrogate.

## Without CoolProp: the demo fluid

`demo` (or `vdW`) is a van der Waals fluid with the critical point of propane.
It needs neither CoolProp nor a 2-D chart, so it runs where CoolProp cannot be
installed, for example in Termux on a phone, and shows every 3-D chart:

```
coolplot demo 3D:pvT --kind all -o demo.png
coolplot demo 3D:all -o demo.html
```

It has the shape of a real fluid (single-phase surface, two-phase dome from the
Maxwell construction, critical point) but it is not propane and its numbers are no
data for design. It draws 3-D diagrams only: no 2-D charts, cycles or network.
The gallery in the README was drawn with it (`gallery_*.png`).
