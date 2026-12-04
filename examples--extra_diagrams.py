"""Generate extra CoolPlot diagrams as PDF: 2D property charts and 3D diagrams.

One entry point for both kinds, with options for the fluids, the output
folder and which kinds to make. Each kind is written as ONE PDF, so a run
produces at most two files:

    diagrams/extra_2d_diagrams.pdf   T-h, T-u, p-u, h-u, rho-h per fluid
    diagrams/extra_3d_diagrams.pdf   3D dome, isolines, surfaces, panels,
                                     COP and quality surfaces per fluid,
                                     plus a domes and a COP comparison

Examples:

    python examples/extra_diagrams.py                       # both PDFs
    python examples/extra_diagrams.py --kind 2d --fluids R290 Water
    python examples/extra_diagrams.py --kind 2d --cycle-fluids     # no cycles
    python examples/extra_diagrams.py --out reports --log-level DEBUG

Requirements: CoolPlot with matplotlib and CoolProp
(pip install -e ".[datascience]"). Every property is computed by CoolProp.

A chart or figure that fails is logged as a warning and skipped; the rest
are still written. The exit code is 0 when at least one page was written,
1 when none was, and 2 for bad arguments.
"""
from __future__ import annotations

import argparse
import logging
import sys
from pathlib import Path
from typing import Callable, Iterator, List, Sequence, Tuple

DEFAULT_FLUIDS = ("R290", "R32", "R134a", "Water")
DIAGRAM_TYPES_2D = ("Ts", "ph", "Th", "Tu", "pu", "hu", "rhoh")
# these charts of a cycle fluid also show its vapour-compression cycle
CYCLE_CHARTS = ("Ts", "ph")
# T-s charts of these refrigerants also get a vapour-compression cycle
DEFAULT_CYCLE_FLUIDS = ("R290", "R32", "R134a")
PDF_NAMES = {"2d": "extra_2d_diagrams.pdf", "3d": "extra_3d_diagrams.pdf"}

log = logging.getLogger("extra_diagrams")


def build_2d(fluids: Sequence[str], cycle_fluids: Sequence[str] = DEFAULT_CYCLE_FLUIDS,
             chart_types: Sequence[str] = DIAGRAM_TYPES_2D) -> Iterator[Tuple[str, Callable]]:
    from coolplot import PropertyDiagram

    for fluid in fluids:
        for dtype in chart_types:
            def make(f=fluid, t=dtype):
                diagram = PropertyDiagram(f, t, units="engineering")
                diagram.set_default_lines(labels=True)
                diagram.title = "{0}: {1}".format(f, t)
                if t in CYCLE_CHARTS and f in cycle_fluids:
                    from coolplot.thermo.cycles import simple_compression
                    diagram.add_cycle(simple_compression(f, T_evap_C=-5, T_cond_C=45, dT_sh_K=5))
                return diagram
            yield "{0} {1}".format(fluid, dtype), make


def build_3d(fluids: Sequence[str]) -> Iterator[Tuple[str, Callable]]:
    from coolplot import diagram3d as d3

    for fluid in fluids:
        yield "{0} 3D dome".format(fluid), lambda f=fluid: d3.plot_3d(f)
        yield "{0} isolines".format(fluid), lambda f=fluid: d3.plot_isolines_3d(f)
        yield "{0} H surface".format(fluid), lambda f=fluid: d3.plot_surface_3d(f, "H")
        yield "{0} panel".format(fluid), lambda f=fluid: d3.plot_panel(f)
        yield "{0} COP surface".format(fluid), lambda f=fluid: d3.plot_cop_surface(f)
        yield "{0} T-h-p surface".format(fluid), lambda f=fluid: d3.plot_thp_surface(f)
        yield "{0} quality lines".format(fluid), lambda f=fluid: d3.plot_quality_lines_3d(f)
    if len(fluids) > 1:
        yield "domes comparison", lambda: d3.plot_compare_domes_3d(list(fluids))
        yield "COP bars", lambda: d3.plot_cop_bars_3d(list(fluids))


def build_orc(fluid: str, t_evap_C: float, t_cond_C: float) -> Tuple[str, Callable]:
    """A T-s chart with an organic Rankine (ORC) cycle.

    The cycle is set by two saturation temperatures; their pressures come
    from CoolProp, so the same CoolProp install is used for the chart.
    """
    def make():
        from CoolProp.CoolProp import PropsSI
        from coolplot import PropertyDiagram
        from coolplot.thermo.cycles import rankine

        p_high = PropsSI("P", "T", t_evap_C + 273.15, "Q", 1, fluid)
        p_low = PropsSI("P", "T", t_cond_C + 273.15, "Q", 1, fluid)
        diagram = PropertyDiagram(fluid, "Ts", units="engineering")
        diagram.set_default_lines(labels=True)
        diagram.title = "{0}: ORC, evap {1:g} C, cond {2:g} C".format(fluid, t_evap_C, t_cond_C)
        diagram.add_cycle(rankine(fluid, p_high_Pa=p_high, p_low_Pa=p_low))
        return diagram

    return "ORC {0}".format(fluid), make


def build_two_stage(fluid: str, t_evap_C: float, t_cond_C: float) -> Tuple[str, Callable]:
    """A T-s chart with a two-stage vapour-compression cycle (flash tank)."""
    def make():
        from coolplot import PropertyDiagram
        from coolplot.thermo.cycles import two_stage

        diagram = PropertyDiagram(fluid, "Ts", units="engineering")
        diagram.set_default_lines(labels=True)
        diagram.title = "{0}: two-stage, evap {1:g} C, cond {2:g} C".format(fluid, t_evap_C, t_cond_C)
        diagram.add_cycle(two_stage(fluid, T_evap_C=t_evap_C, T_cond_C=t_cond_C))
        return diagram

    return "two-stage {0}".format(fluid), make


def write_2d(items: Iterator[Tuple[str, Callable]], out_dir: Path) -> int:
    """Write the 2D charts that succeed into one PDF with coolplot.save_pdf."""
    from coolplot import save_pdf

    charts = []
    for name, make in items:
        try:
            charts.append(make())
        except Exception as err:  # skip this chart, keep the rest
            log.warning("skipped 2d %s: %s", name, err)
    if not charts:
        return 0
    target = out_dir / PDF_NAMES["2d"]
    save_pdf(target, charts, metadata={"Title": "CoolPlot extra 2D diagrams"})
    log.info("wrote %s with %d pages", target, len(charts))
    return len(charts)


def write_3d(items: Iterator[Tuple[str, Callable]], out_dir: Path) -> int:
    """Write the 3D figures that succeed into one PDF, closing each after use."""
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    from matplotlib.backends.backend_pdf import PdfPages

    target = out_dir / PDF_NAMES["3d"]
    written = 0
    with PdfPages(target, metadata={"Title": "CoolPlot extra 3D diagrams"}) as pdf:
        for name, make in items:
            try:
                fig = make()
            except Exception as err:  # skip this figure, keep the rest
                log.warning("skipped 3d %s: %s", name, err)
                continue
            pdf.savefig(fig, bbox_inches="tight")
            plt.close(fig)
            written += 1
    if written:
        log.info("wrote %s with %d pages", target, written)
    else:
        target.unlink(missing_ok=True)
    return written


def clean_fluids(names: Sequence[str]) -> List[str]:
    """Strip blanks and duplicates from fluid names, keeping their order."""
    seen: List[str] = []
    for name in names:
        name = name.strip()
        if name and name not in seen:
            seen.append(name)
    return seen


def read_fluids_file(path: Path) -> List[str]:
    """Fluid names from a text file: one per line, '#' starts a comment."""
    names = []
    for line in path.read_text(encoding="utf-8").splitlines():
        names.append(line.split("#", 1)[0])
    return clean_fluids(names)


def planned_names(args: argparse.Namespace) -> Tuple[List[str], List[str]]:
    """Chart names and PDF file names a run would produce, without CoolProp."""
    charts: List[str] = []
    files: List[str] = []
    if args.kind in ("2d", "all"):
        files.append(str(args.out / PDF_NAMES["2d"]))
        charts += ["{0} {1}".format(f, t) for f in args.fluids for t in args.charts]
        if args.orc_fluid:
            charts.append("ORC {0}".format(args.orc_fluid))
        if args.two_stage_fluid:
            charts.append("two-stage {0}".format(args.two_stage_fluid))
    if args.kind in ("3d", "all"):
        files.append(str(args.out / PDF_NAMES["3d"]))
        charts += ["{0} 3D set".format(f) for f in args.fluids]
    return charts, files


def dry_run(args: argparse.Namespace) -> int:
    charts, files = planned_names(args)
    print("would write {0} chart(s) into {1} file(s):".format(len(charts), len(files)))
    for name in charts:
        print("  chart", name)
    for name in files:
        print("  file ", name)
    return 0


def parse_args(argv: Sequence[str]) -> argparse.Namespace:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--kind", choices=("2d", "3d", "all"), default="all", help="which PDFs to make")
    ap.add_argument("--fluids", nargs="+", default=list(DEFAULT_FLUIDS), help="CoolProp fluid names")
    ap.add_argument("--cycle-fluids", nargs="*", default=list(DEFAULT_CYCLE_FLUIDS),
                    help="refrigerants whose T-s chart gets a cycle (empty for none)")
    ap.add_argument("--orc-fluid", default=None,
                    help="organic fluid for an ORC T-s chart (for example R245fa); off if not given")
    ap.add_argument("--orc-evap", type=float, default=90.0, help="ORC evaporation temperature, C")
    ap.add_argument("--orc-cond", type=float, default=30.0, help="ORC condensation temperature, C")
    ap.add_argument("--two-stage-fluid", default=None,
                    help="refrigerant for a two-stage T-s chart (for example R290); off if not given")
    ap.add_argument("--two-stage-evap", type=float, default=-5.0, help="two-stage evaporation temperature, C")
    ap.add_argument("--two-stage-cond", type=float, default=45.0, help="two-stage condensation temperature, C")
    ap.add_argument("--charts", nargs="+", default=list(DIAGRAM_TYPES_2D), metavar="TYPE",
                    help="which 2D chart types to make, for example --charts Ts ph (default: all)")
    ap.add_argument("--fluids-file", type=Path, default=None,
                    help="read fluid names from a text file, one per line; '#' starts a comment. "
                         "Replaces --fluids when given.")
    ap.add_argument("--force", action="store_true",
                    help="overwrite PDFs that already exist in the output folder")
    ap.add_argument("--dry-run", action="store_true",
                    help="list the charts and files that would be written, without computing anything")
    ap.add_argument("--out", type=Path, default=Path("diagrams"), help="output folder")
    ap.add_argument("--log-level", default="INFO", choices=("DEBUG", "INFO", "WARNING", "ERROR"))
    return ap.parse_args(argv)


def main(argv: Sequence[str] = ()) -> int:
    args = parse_args(list(argv) or sys.argv[1:])
    logging.basicConfig(level=getattr(logging, args.log_level), format="%(levelname)s %(message)s")
    if args.fluids_file is not None:
        if not args.fluids_file.is_file():
            log.error("fluids file not found: %s", args.fluids_file)
            return 2
        args.fluids = read_fluids_file(args.fluids_file)
    fluids = clean_fluids(args.fluids)
    if not fluids:
        log.error("give at least one fluid name, for example --fluids R290 Water")
        return 2
    args.fluids = fluids
    unknown_types = [c for c in args.charts if c not in DIAGRAM_TYPES_2D]
    if unknown_types:
        log.error("unknown chart type(s): %s; choose from %s",
                  ", ".join(unknown_types), ", ".join(DIAGRAM_TYPES_2D))
        return 2
    unknown_cycles = [f for f in args.cycle_fluids if f not in fluids]
    if unknown_cycles:
        log.warning("--cycle-fluids %s not in --fluids; they get no cycle", ", ".join(unknown_cycles))
    if args.dry_run:
        return dry_run(args)
    existing = [f for f in planned_names(args)[1] if Path(f).exists()]
    if existing and not args.force:
        log.error("these files already exist, use --force to overwrite: %s", ", ".join(existing))
        return 2
    args.out.mkdir(parents=True, exist_ok=True)
    kinds: List[str] = ["2d", "3d"] if args.kind == "all" else [args.kind]
    total = 0
    for kind in kinds:
        if kind == "2d":
            items = list(build_2d(args.fluids, args.cycle_fluids, args.charts))
            if args.orc_fluid:
                items.append(build_orc(args.orc_fluid, args.orc_evap, args.orc_cond))
            if args.two_stage_fluid:
                items.append(build_two_stage(args.two_stage_fluid, args.two_stage_evap, args.two_stage_cond))
            total += write_2d(iter(items), args.out)
        else:
            total += write_3d(build_3d(args.fluids), args.out)
    if total == 0:
        log.error("no page could be written")
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
