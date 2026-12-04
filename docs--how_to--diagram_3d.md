# 3D diagrams

All of them at once: `python -m coolplot.diagram3d R290 --out figures`.

```python
from coolplot.diagram3d import plot_3d
plot_3d("R290", axes=("s", "T", "p"), path="R290_3d.png")
```

Axes can be any three of `T`, `s`, `h`, `p`, `v`. Needs matplotlib.

## Other programming languages

The core is written in C++ with a C API (`cpp/include/coolplot/capi.h`).
Any language that can call C (Rust, Go, C#, Java via JNI, Julia, JavaScript
via WebAssembly or Node FFI) can use it; the Python 3D module above is
the reference for the 3D layout.

## More 3D plots

```python
from coolplot.diagram3d import plot_surface_3d, plot_isolines_3d
plot_surface_3d("R290", "H")                       # property surface over T and p
plot_isolines_3d("R290", pressures_bar=(1, 5, 10)) # dome with isobars
```

## Data science and machine learning

```python
from coolplot.datascience import make_dataset, fit_surrogate
df = make_dataset("R290", outputs=("H", "S"), n=3000)   # pandas DataFrame
model, metrics = fit_surrogate(df, "H", model="mlp")     # "poly", "forest" or "mlp"
```

The notebook `examples/notebooks/coolplot_3d_datascience.ipynb` shows all of it.
Install with `pip install "coolplot[datascience]"`.

## More diagrams and other languages

`plot_heatmap`, `plot_contour_3d` and `plot_panel` add a heat map, a surface
with floor contours, and a T-s / p-h / 3D panel. `export_json` writes the dome
for the JavaScript viewer. The language examples are in `examples/languages/` (see its README).

## 3D circuit model

```python
from coolplot.circuit3d import cycle_states, plot_circuit_3d, plot_cycle_3d
states = cycle_states("R290", T_evap_C=-5, T_cond_C=45)
plot_circuit_3d(states, path="circuit.png")     # compressor, condenser, valve, evaporator
plot_cycle_3d("R290", states, path="cycle.png") # the cycle on the 3D dome
```

## COP, T(h, p) and quality lines

`plot_cop_surface("R290")`, `plot_thp_surface("R290")` and `plot_quality_lines_3d("R290")`.

## Comparison, efficiency and animation

```python
from coolplot.diagram3d import plot_3d, plot_cop_surface, plot_compare_domes_3d, rotate_gif
plot_cop_surface("R290", relative=True)              # COP / Carnot COP
plot_compare_domes_3d(["R290", "R32", "R1234yf"])
rotate_gif(plot_3d("R290"), "dome.gif")              # needs Pillow
```

## Humid air, COP bars and other cycle axes

```python
from coolplot.diagram3d import plot_humid_air_3d, plot_cop_bars_3d
from coolplot.circuit3d import plot_cycle_3d
plot_humid_air_3d()
plot_cop_bars_3d(["R290", "R32", "R1234yf"], t_cond_c=(35, 45, 55))
plot_cycle_3d("R290", axes=("h", "T", "p"))
```
