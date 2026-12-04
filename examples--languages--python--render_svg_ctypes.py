"""Render a scene JSON to SVG by calling the C library with ctypes (no CoolPlot Python
package needed). Author: H. S. Khalsa.   python render_svg_ctypes.py LIB scene.json out.svg"""
import ctypes
import sys

lib = ctypes.CDLL(sys.argv[1])
lib.coolplot_version.restype = ctypes.c_char_p
lib.coolplot_scene_to_svg.argtypes = [ctypes.c_char_p, ctypes.c_int, ctypes.c_int, ctypes.c_void_p,
                                      ctypes.c_char_p, ctypes.POINTER(ctypes.c_void_p),
                                      ctypes.POINTER(ctypes.c_void_p)]
lib.coolplot_free.argtypes = [ctypes.c_void_p]

svg, err = ctypes.c_void_p(), ctypes.c_void_p()
rc = lib.coolplot_scene_to_svg(open(sys.argv[2], "rb").read(), 900, 600, None, b"py",
                               ctypes.byref(svg), ctypes.byref(err))
if rc:
    sys.exit("error: " + ctypes.string_at(err).decode())
open(sys.argv[3], "wb").write(ctypes.string_at(svg))
lib.coolplot_free(svg)
print("CoolPlot core", lib.coolplot_version().decode(), "wrote", sys.argv[3])
