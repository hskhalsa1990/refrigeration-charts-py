# Extra diagrams

`extra_diagrams.py` writes extra CoolPlot charts as PDF. It makes two kinds
of file, and each kind goes into a single PDF:

| Kind | File | Pages |
|------|------|-------|
| `2d` | `diagrams/extra_2d_diagrams.pdf` | T-s, p-h, T-h, T-u, p-u, h-u and rho-h per fluid |
| `3d` | `diagrams/extra_3d_diagrams.pdf` | 3D dome, isolines, H surface, panel, COP surface, T-h-p surface, quality lines per fluid, plus a domes and a COP comparison |

The T-s and p-h charts of a refrigerant listed in `--cycle-fluids` also show a
vapour-compression cycle (evaporating -5 °C, condensing 45 °C, 5 K
superheat). R744 (CO₂) is left out, because 45 °C is above its critical
temperature and a simple subcritical cycle does not apply.

## Install

```
pip install -e ".[datascience]"    # from the project folder
```

CoolProp is required, since every property is computed by it.

## Run

```
python examples/extra_diagrams.py                          # both PDFs, default fluids
python examples/extra_diagrams.py --kind 2d                # only the 2D PDF
python examples/extra_diagrams.py --kind 3d --fluids R744 R290
python examples/extra_diagrams.py --cycle-fluids           # no cycles on T-s charts
python examples/extra_diagrams.py --kind 2d --orc-fluid R245fa --orc-evap 90 --orc-cond 30
python examples/extra_diagrams.py --kind 2d --two-stage-fluid R290 --two-stage-evap -5 --two-stage-cond 45
python examples/extra_diagrams.py --out reports --log-level DEBUG
```

## Options

| Option | Default | Meaning |
|--------|---------|---------|
| `--kind` | `all` | `2d`, `3d` or `all` |
| `--fluids` | `R290 R32 R134a Water` | CoolProp fluid names; blanks and repeats are dropped |
| `--cycle-fluids` | `R290 R32 R134a` | Fluids whose T-s chart gets a cycle; none if left empty |
| `--out` | `diagrams` | Output folder, created if missing |
| `--orc-fluid` | off | Adds an ORC (organic Rankine) T-s chart for this fluid |
| `--orc-evap` | `90` | ORC evaporation temperature, °C |
| `--orc-cond` | `30` | ORC condensation temperature, °C |
| `--two-stage-fluid` | off | Adds a two-stage (flash tank) T-s chart for this refrigerant |
| `--two-stage-evap` | `-5` | Two-stage evaporation temperature, °C |
| `--two-stage-cond` | `45` | Two-stage condensation temperature, °C |
| `--charts` | all | 2D chart types to make, for example `Ts ph`: `Ts ph Th Tu pu hu rhoh` |
| `--dry-run` | off | List the charts and files that would be written, without computing |
| `--fluids-file` | off | Read fluid names from a text file (one per line, `#` comments); replaces `--fluids` |
| `--force` | off | Overwrite PDFs that already exist in the output folder |
| `--log-level` | `INFO` | `DEBUG`, `INFO`, `WARNING` or `ERROR` |

## Exit codes

| Code | Meaning |
|------|---------|
| 0 | At least one page was written |
| 1 | No page could be written |
| 2 | Bad arguments, such as no fluid names |

A chart or figure that fails (for example, a fluid CoolProp does not know)
is logged as a warning and skipped. The other pages are still written.

## Tests

```
pytest tests/test_extra_diagrams.py
```

The tests that do not need CoolPlot run anywhere. The two that build charts
are skipped if CoolPlot is not installed.

## Samples

`samples/sample_charts_illustrative.pdf` and `samples/sample_3d_charts_illustrative.pdf`
show the chart style with made-up data. It is not fluid property data and was not made with CoolProp.

## Data cleaning

`clean_data.py` cleans a CSV of measured points before plotting (needs pandas):

```
python examples/clean_data.py measurements.csv cleaned.csv --keys T_C p_bar --range p_bar 0.1 50
```
