# CoolPlot in other languages (author: H. S. Khalsa)

The C++ core exposes a C API (`cpp/include/coolplot/capi.h`), so any language that can call C can use it.

Build the shared library (no CMake needed):

    cd cpp
    g++ -std=c++17 -O2 -shared -fPIC -DCOOLPLOT_CORE_VERSION='"1.14.0"' -Iinclude -Ithird_party src/*.cpp -o libcoolplot_core.so

| Language | File | Status |
|---|---|---|
| C | `c/render_svg.c` | compiled and run |
| C++ | `cpp/render_svg.cpp` | compiled and run |
| Python (ctypes) | `python/render_svg_ctypes.py` | run |
| JavaScript (Node) | `javascript/dome_svg.js` | run |
| TypeScript | `typescript/dome_svg.ts` | run with Node 22.6+ (`--experimental-strip-types`); `tsc` not run |
| HTML5 + Bootstrap 5 + JavaScript | `web/index.html` | script syntax checked in Node; page itself not opened in a browser |
| Java 21 | `java/RenderSvg.java` | written, NOT run (the JDK here could not compile it) |
| Perl | `perl_dome_svg.pl` | run (core modules only) |
| Rust, Go, Julia, R, C# | below | sketches, NOT compiled |

Run (from the repository root):

    gcc examples/languages/c/render_svg.c -Icpp/include -Lcpp -lcoolplot_core -o render_c
    LD_LIBRARY_PATH=cpp ./render_c cpp/tests/data/conformance_scene.json out.svg
    python -m coolplot.diagram3d R290   # also writes R290_dome.json
    node examples/languages/javascript/dome_svg.js R290_dome.json dome.svg

Web viewer: put `dome.json` next to `web/index.html` and run `python -m http.server` in `web/`.

TypeScript: `node --experimental-strip-types examples/languages/typescript/dome_svg.ts dome.json dome.svg`

Java: `java --enable-preview --source 21 --enable-native-access=ALL-UNNAMED examples/languages/java/RenderSvg.java cpp/libcoolplot_core.so cpp/tests/data/conformance_scene.json out.svg`

## Sketches for other languages (not compiled or run here; check against `capi.h`)

All call `coolplot_scene_to_svg(scene_json, width, height, margins_or_null, id_prefix, &svg, &err)`
and free results with `coolplot_free`.

**Rust**
```rust
extern "C" { fn coolplot_scene_to_svg(j:*const c_char,w:c_int,h:c_int,m:*const f64,p:*const c_char,
  svg:*mut *mut c_char,err:*mut *mut c_char)->c_int; fn coolplot_free(t:*mut c_char); }
```
**Go (cgo)**: `#cgo LDFLAGS: -lcoolplot_core` and `#include "coolplot/capi.h"`, then `C.coolplot_scene_to_svg(...)`.

**Julia**: `ccall((:coolplot_scene_to_svg, "libcoolplot_core"), Cint, (Cstring, Cint, Cint, Ptr{Cdouble}, Cstring, Ptr{Ptr{UInt8}}, Ptr{Ptr{UInt8}}), json, 900, 600, C_NULL, "jl", svg, err)`

**R**: wrap the C call in a small shim with `.C`/Rcpp, or use the `dyn.load` interface.

**C# (.NET)**: `[DllImport("coolplot_core")] static extern int coolplot_scene_to_svg(string j, int w, int h, IntPtr m, string p, out IntPtr svg, out IntPtr err);`

**Go (cgo)**: `/* #cgo LDFLAGS: -lcoolplot_core */` and `#include "coolplot/capi.h"`, then call `C.coolplot_scene_to_svg(cJSON, 900, 600, nil, prefix, &svg, &err)`.

**Rust**: declare the `extern "C"` functions above, link with `-l coolplot_core`, and pass `CString`s.
