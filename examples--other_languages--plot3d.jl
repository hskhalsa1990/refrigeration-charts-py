# Draws the JSON of `coolplot R290 3D:pvT -o r290.json` in 3-D.
#   julia plot3d.jl r290.json r290.html        (needs: using Pkg; Pkg.add(["JSON3", "PlotlyJS"]))
using JSON3, PlotlyJS

input, output = length(ARGS) >= 1 ? ARGS[1] : error("usage: julia plot3d.jl data.json [out.html]"),
                length(ARGS) >= 2 ? ARGS[2] : "plot3d.html"
d = JSON3.read(read(input, String))
rows(m) = [[v === nothing ? NaN : Float64(v) for v in r] for r in m]
grid(m) = reduce(hcat, rows(m))'            # list of rows -> matrix

traces = GenericTrace[
    surface(x = grid(d.surface.x), y = grid(d.surface.y), z = grid(d.surface.z),
            opacity = 0.55, colorscale = "Viridis", showscale = false, name = "single phase"),
    surface(x = grid(d.dome.x), y = grid(d.dome.y), z = grid(d.dome.z), opacity = 0.4,
            colorscale = [[0, "darkorange"], [1, "gold"]], showscale = false, name = "two phase"),
    scatter3d(x = collect(d.liquid.x), y = collect(d.liquid.y), z = collect(d.liquid.z), mode = "lines",
              name = "saturated liquid", line = attr(color = "royalblue", width = 6)),
    scatter3d(x = collect(d.vapour.x), y = collect(d.vapour.y), z = collect(d.vapour.z), mode = "lines",
              name = "saturated vapour", line = attr(color = "crimson", width = 6)),
    scatter3d(x = [d.critical[1]], y = [d.critical[2]], z = [d.critical[3]], mode = "markers",
              name = "critical point", marker = attr(color = "black", size = 5)),
]
for cycle in d.cycles, chain in cycle.chains
    at(n) = cycle.points[Symbol(string(n))]
    push!(traces, scatter3d(x = [at(n)[1] for n in chain], y = [at(n)[2] for n in chain],
                            z = [at(n)[3] for n in chain], mode = "lines", name = cycle.name))
end
layout = Layout(title = d.title, margin = attr(l = 0, r = 0, t = 40, b = 0),
                scene = attr(xaxis_title = d.labels[1], yaxis_title = d.labels[2], zaxis_title = d.labels[3]))
savefig(plot(traces, layout), output)
println("wrote ", output)
