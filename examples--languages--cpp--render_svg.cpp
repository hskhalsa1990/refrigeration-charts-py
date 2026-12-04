// The same through C++17 (the C API is extern "C"). Author: H. S. Khalsa
#include <cstdio>
#include <fstream>
#include <memory>
#include <sstream>
#include <string>
#include "coolplot/capi.h"

int main(int argc, char** argv) {
    if (argc < 3) { std::fprintf(stderr, "usage: %s scene.json out.svg\n", argv[0]); return 2; }
    std::ifstream in(argv[1]);
    std::stringstream ss; ss << in.rdbuf();
    char* raw = nullptr; char* err = nullptr;
    if (coolplot_scene_to_svg(ss.str().c_str(), 900, 600, nullptr, "cpp", &raw, &err)) {
        std::fprintf(stderr, "error: %s\n", err ? err : "?"); coolplot_free(err); return 1;
    }
    std::unique_ptr<char, void (*)(char*)> svg(raw, coolplot_free);
    std::ofstream(argv[2]) << svg.get();
    std::printf("CoolPlot core %s: wrote %s\n", coolplot_version(), argv[2]);
}
