/* Render a scene JSON to SVG through the CoolPlot C API. Author: H. S. Khalsa
 * Build: see ../README.md */
#include <stdio.h>
#include <stdlib.h>
#include "coolplot/capi.h"

int main(int argc, char** argv) {
    if (argc < 3) { fprintf(stderr, "usage: %s scene.json out.svg\n", argv[0]); return 2; }
    FILE* f = fopen(argv[1], "rb");
    if (!f) { perror("open"); return 1; }
    fseek(f, 0, SEEK_END); long n = ftell(f); fseek(f, 0, SEEK_SET);
    char* json = malloc(n + 1);
    if (fread(json, 1, n, f) != (size_t)n) { fclose(f); return 1; }
    json[n] = 0; fclose(f);
    char *svg = NULL, *err = NULL;
    if (coolplot_scene_to_svg(json, 900, 600, NULL, "c", &svg, &err)) {
        fprintf(stderr, "error: %s\n", err ? err : "?"); coolplot_free(err); free(json); return 1;
    }
    FILE* o = fopen(argv[2], "wb"); fputs(svg, o); fclose(o);
    printf("CoolPlot core %s: wrote %s\n", coolplot_version(), argv[2]);
    coolplot_free(svg); free(json);
    return 0;
}
