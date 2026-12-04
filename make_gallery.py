# -*- coding: utf-8 -*-
"""Draw sheets of 3-D charts of a fluid: every kind of chart for each preset, and a cycle.

    python make_gallery.py            # a van der Waals model fluid: needs only numpy and matplotlib
    python make_gallery.py R290       # a real fluid from CoolProp
    python make_gallery.py Water out  # into the folder ./out

It writes gallery_<name>_<preset>.png (the six kinds of chart of one preset on a sheet) and
gallery_<name>_cycle.png (a vapour compression cycle drawn into three presets).

The model fluid ("vdw") is a van der Waals fluid with the critical point of propane and a constant
heat capacity; its saturation lines come from the Maxwell construction. It has the right shape of
every diagram but its numbers are not those of any real fluid.
"""
import os
import sys

import numpy as np

from coolplot.core.state import StatePoint
from coolplot.surface3d import KINDS, PRESETS, surface_3d

T_C, P_C, RHO_C = 369.9, 42.5e5, 220.5
V_C = 1.0 / RHO_C
R_GAS = 8.0 * P_C * V_C / (3.0 * T_C)
A_VDW, B_VDW, CV = 3.0 * P_C * V_C ** 2, V_C / 3.0, 6.0 * R_GAS


def _volumes(t, p):
    """The real volumes of the van der Waals equation at t and p, smallest first."""
    roots = np.roots([p, -(p * B_VDW + R_GAS * t), A_VDW, -A_VDW * B_VDW])
    real = sorted(float(r.real) for r in roots if abs(r.imag) < 1e-9 * max(1.0, abs(r.real)) and r.real > B_VDW)
    if not real:
        raise ValueError("no volume at T={0}, p={1}".format(t, p))
    return real


def _gibbs(t, p, v):
    h = CV * t - A_VDW / v + p * v
    s = CV * np.log(t) + R_GAS * np.log(v - B_VDW)
    return h - t * s


def _p_sat(t):
    if t >= T_C:
        raise ValueError("T is above the critical temperature")
    spinodal = np.roots([-R_GAS * t, 2.0 * A_VDW, -4.0 * A_VDW * B_VDW, 2.0 * A_VDW * B_VDW ** 2])
    vs = sorted(float(r.real) for r in spinodal if abs(r.imag) < 1e-9 and r.real > B_VDW)
    p_of = lambda v: R_GAS * t / (v - B_VDW) - A_VDW / v ** 2
    low, high = max(p_of(vs[-1]), 1e-6 * P_C) if len(vs) >= 2 else 1e-6 * P_C, p_of(vs[0]) if vs else P_C
    for _ in range(80):
        mid = 0.5 * (low + high)
        roots = _volumes(t, mid)
        if len(roots) < 3 or _gibbs(t, mid, roots[0]) < _gibbs(t, mid, roots[-1]):
            low = mid          # the liquid is the stable one: the pressure is above saturation
        else:
            high = mid
    return 0.5 * (low + high)


T_TRIPLE = 0.45 * T_C


def vdw_props(out, *args):
    """The van der Waals model fluid with the signature of CoolProp's PropsSI."""
    if len(args) == 1:
        return {"Ttriple": T_TRIPLE, "Tcrit": T_C, "pcrit": P_C, "Tmax": 1000.0,
                "ptriple": _p_sat(T_TRIPLE), "rhocrit": RHO_C}[out]
    (n1, v1, n2, v2, _fluid) = args
    if (n1, n2) == ("T", "Q"):
        t, p = v1, _p_sat(v1)
        roots = _volumes(t, p)
        v = roots[0] if v2 == 0 else roots[-1]
    elif (n1, n2) == ("T", "P"):
        t, p = v1, v2
        roots = _volumes(t, p)
        if t < T_C and len(roots) > 1:
            v = roots[0] if p > _p_sat(t) else roots[-1]
        else:
            v = roots[-1]
    else:
        raise ValueError("unsupported inputs {0}, {1}".format(n1, n2))
    h = CV * t - A_VDW / v + p * v
    s = CV * np.log(t) + R_GAS * np.log(v - B_VDW)
    return {"T": t, "P": p, "D": 1.0 / v, "H": h, "S": s}[out]


def vdw_cycle(t_evap=270.0, t_cond=330.0, superheat=5.0, subcool=2.0, eta=0.75):
    """A vapour compression cycle of the model fluid as {number: StatePoint}."""
    def at(t, p):
        return StatePoint(T=t, p=p, h=vdw_props("H", "T", t, "P", p, "m"), s=vdw_props("S", "T", t, "P", p, "m"),
                          v=1.0 / vdw_props("D", "T", t, "P", p, "m"))
    p_evap, p_cond = (vdw_props("P", "T", t, "Q", 1, "m") for t in (t_evap, t_cond))
    s1 = at(t_evap + superheat, p_evap)
    lo, hi = s1["T"], 900.0
    for _ in range(80):                              # isentropic outlet temperature
        mid = 0.5 * (lo + hi)
        lo, hi = (mid, hi) if vdw_props("S", "T", mid, "P", p_cond, "m") < s1["s"] else (lo, mid)
    h2 = s1["h"] + (vdw_props("H", "T", lo, "P", p_cond, "m") - s1["h"]) / eta
    lo, hi = s1["T"], 900.0
    for _ in range(80):                              # outlet temperature at the real enthalpy
        mid = 0.5 * (lo + hi)
        lo, hi = (mid, hi) if vdw_props("H", "T", mid, "P", p_cond, "m") < h2 else (lo, mid)
    s2 = at(0.5 * (lo + hi), p_cond)
    s3 = at(t_cond - subcool, p_cond)
    liquid = [vdw_props(k, "T", t_evap, "Q", 0, "m") for k in ("H", "S", "D")]
    vapour = [vdw_props(k, "T", t_evap, "Q", 1, "m") for k in ("H", "S", "D")]
    x = (s3["h"] - liquid[0]) / (vapour[0] - liquid[0])
    s4 = StatePoint(T=t_evap, p=p_evap, h=s3["h"], s=liquid[1] + x * (vapour[1] - liquid[1]),
                    v=1.0 / liquid[2] + x * (1.0 / vapour[2] - 1.0 / liquid[2]))
    return {1: s1, 2: s2, 3: s3, 4: s4}


def main(fluid="vdw", folder="."):
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.image as mpimg
    import matplotlib.pyplot as plt
    import tempfile
    if fluid == "vdw":
        props, label, states = vdw_props, "van der Waals model fluid", vdw_cycle()
    else:
        from coolplot.thermo import cycles
        props, label = None, fluid
        states = dict(cycles.simple_compression(fluid, -5.0, 45.0).states)
    os.makedirs(folder, exist_ok=True)
    name = "vdw" if fluid == "vdw" else fluid.replace("[", "").replace("]", "").replace("&", "_").replace(".", "")

    def sheet(path, title, panels, rows, columns):
        figure, grid = plt.subplots(rows, columns, figsize=(4.4 * columns, 3.6 * rows + 0.5), squeeze=False)
        for axis, image in zip(grid.flat, panels):
            axis.imshow(image)
            axis.axis("off")
        figure.suptitle(title, fontsize=13)
        figure.tight_layout()
        figure.savefig(path, dpi=100)
        plt.close(figure)
        print("wrote " + path)

    with tempfile.TemporaryDirectory() as scratch:
        def panel(preset, kind, cycles=None):
            figure = surface_3d(label, preset, points=40, props=props, kind=kind, title=kind if cycles is None else preset,
                                cycles=cycles)
            path = os.path.join(scratch, "p.png")
            figure.savefig(path, dpi=55)
            return mpimg.imread(path)
        for preset in PRESETS:
            sheet(os.path.join(folder, "gallery_{0}_{1}.png".format(name, preset)),
                  "{0}: {1}".format(label, preset), [panel(preset, kind) for kind in KINDS], 2, 3)
        sheet(os.path.join(folder, "gallery_{0}_cycle.png".format(name)), "{0}: a vapour compression cycle".format(label),
              [panel(preset, "surface", [("cycle", states)]) for preset in ("pvT", "Tsp", "phT")], 1, 3)


if __name__ == "__main__":
    main(*sys.argv[1:3])
