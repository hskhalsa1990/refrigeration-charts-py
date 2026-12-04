# Draws the JSON of `coolplot R290 3D:pvT -o r290.json` in 3-D.
#   Rscript plot3d.R r290.json r290.html      (needs: install.packages(c("jsonlite", "plotly", "htmlwidgets")))
library(jsonlite)
library(plotly)

args <- commandArgs(trailingOnly = TRUE)
if (length(args) < 1) stop("usage: Rscript plot3d.R data.json [out.html]")
output <- if (length(args) >= 2) args[2] else "plot3d.html"
d <- fromJSON(args[1], simplifyVector = FALSE)
grid <- function(m) t(sapply(m, function(r) sapply(r, function(v) if (is.null(v)) NA_real_ else v)))

p <- plot_ly() |>
  add_surface(x = grid(d$surface$x), y = grid(d$surface$y), z = grid(d$surface$z), opacity = 0.55,
              colorscale = "Viridis", showscale = FALSE, name = "single phase") |>
  add_surface(x = grid(d$dome$x), y = grid(d$dome$y), z = grid(d$dome$z), opacity = 0.4,
              colorscale = list(c(0, "darkorange"), c(1, "gold")), showscale = FALSE, name = "two phase") |>
  add_trace(type = "scatter3d", mode = "lines", x = unlist(d$liquid$x), y = unlist(d$liquid$y), z = unlist(d$liquid$z),
            name = "saturated liquid", line = list(color = "royalblue", width = 6)) |>
  add_trace(type = "scatter3d", mode = "lines", x = unlist(d$vapour$x), y = unlist(d$vapour$y), z = unlist(d$vapour$z),
            name = "saturated vapour", line = list(color = "crimson", width = 6)) |>
  add_trace(type = "scatter3d", mode = "markers", x = d$critical[[1]], y = d$critical[[2]], z = d$critical[[3]],
            name = "critical point", marker = list(color = "black", size = 5))
for (cycle in d$cycles) {
  for (chain in cycle$chains) {
    pts <- lapply(chain, function(n) unlist(cycle$points[[as.character(n)]]))
    p <- add_trace(p, type = "scatter3d", mode = "lines", name = cycle$name,
                   x = sapply(pts, `[`, 1), y = sapply(pts, `[`, 2), z = sapply(pts, `[`, 3))
  }
}
p <- layout(p, title = d$title, scene = list(xaxis = list(title = d$labels[[1]]),
            yaxis = list(title = d$labels[[2]]), zaxis = list(title = d$labels[[3]])))
htmlwidgets::saveWidget(p, output, selfcontained = TRUE)
cat("wrote", output, "\n")
