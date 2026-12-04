// Java 21 (Foreign Function & Memory API, preview in 21): render a scene JSON to SVG
// through the CoolPlot C API. Author: H. S. Khalsa
//   java --enable-preview --source 21 RenderSvg.java LIB scene.json out.svg
// On Java 22+ rename allocateUtf8String -> allocateFrom and getUtf8String -> getString.
import java.lang.foreign.*;
import java.lang.invoke.MethodHandle;
import java.nio.file.*;

public class RenderSvg {
    public static void main(String[] a) throws Throwable {
        if (a.length < 3) { System.err.println("usage: RenderSvg LIB scene.json out.svg"); System.exit(2); }
        Linker linker = Linker.nativeLinker();
        try (Arena arena = Arena.ofConfined()) {
            SymbolLookup lib = SymbolLookup.libraryLookup(Path.of(a[0]), arena);
            MethodHandle toSvg = linker.downcallHandle(lib.find("coolplot_scene_to_svg").orElseThrow(),
                FunctionDescriptor.of(ValueLayout.JAVA_INT, ValueLayout.ADDRESS, ValueLayout.JAVA_INT,
                    ValueLayout.JAVA_INT, ValueLayout.ADDRESS, ValueLayout.ADDRESS,
                    ValueLayout.ADDRESS, ValueLayout.ADDRESS));
            MethodHandle version = linker.downcallHandle(lib.find("coolplot_version").orElseThrow(),
                FunctionDescriptor.of(ValueLayout.ADDRESS));
            MethodHandle free = linker.downcallHandle(lib.find("coolplot_free").orElseThrow(),
                FunctionDescriptor.ofVoid(ValueLayout.ADDRESS));
            MemorySegment json = arena.allocateUtf8String(Files.readString(Path.of(a[1])));
            MemorySegment svg = arena.allocate(ValueLayout.ADDRESS);
            MemorySegment err = arena.allocate(ValueLayout.ADDRESS);
            int rc = (int) toSvg.invokeExact(json, 900, 600, MemorySegment.NULL,
                arena.allocateUtf8String("java"), svg, err);
            if (rc != 0) {
                throw new RuntimeException(err.get(ValueLayout.ADDRESS, 0)
                    .reinterpret(Long.MAX_VALUE).getUtf8String(0));
            }
            MemorySegment text = svg.get(ValueLayout.ADDRESS, 0);
            Files.writeString(Path.of(a[2]), text.reinterpret(Long.MAX_VALUE).getUtf8String(0));
            free.invokeExact(text);
            MemorySegment v = ((MemorySegment) version.invokeExact()).reinterpret(64);
            System.out.println("CoolPlot core " + v.getUtf8String(0) + " wrote " + a[2]);
        }
    }
}
