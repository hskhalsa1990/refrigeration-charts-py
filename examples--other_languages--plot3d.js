// Draws the JSON of `coolplot R290 3D:pvT -o r290.json` as an interactive 3-D page.
//   node plot3d.js r290.json r290.html      (the page loads plotly.js from the internet)
const fs = require("fs");

const [input, output = "plot3d.html"] = process.argv.slice(2);
if (!input) { console.error("usage: node plot3d.js data.json [out.html]"); process.exit(2); }
const d = JSON.parse(fs.readFileSync(input, "utf8"));

const traces = [
  { type: "surface", ...d.surface, opacity: 0.55, colorscale: "Viridis", showscale: false, name: "single phase", hoverinfo: "skip" },
  ...(d.dome ? [{ type: "surface", ...d.dome, opacity: 0.4, colorscale: [[0, "darkorange"], [1, "gold"]],
                  showscale: false, name: "two phase", hoverinfo: "skip" }] : []),
  { type: "scatter3d", mode: "lines", ...d.liquid, name: "saturated liquid", line: { color: "royalblue", width: 6 } },
  { type: "scatter3d", mode: "lines", ...d.vapour, name: "saturated vapour", line: { color: "crimson", width: 6 } },
  { type: "scatter3d", mode: "markers", x: [d.critical[0]], y: [d.critical[1]], z: [d.critical[2]],
    name: "critical point", marker: { color: "black", size: 5 } },
];
const colors = ["darkorange", "seagreen", "purple", "brown"];
d.cycles.forEach((cycle, i) => {
  const at = (n) => cycle.points[String(n)];
  cycle.chains.forEach((chain, k) => traces.push({
    type: "scatter3d", mode: "lines", name: cycle.name, legendgroup: cycle.name, showlegend: k === 0,
    x: chain.map((n) => at(n)[0]), y: chain.map((n) => at(n)[1]), z: chain.map((n) => at(n)[2]),
    line: { color: colors[i % colors.length], width: 6 } }));
  const numbers = Object.keys(cycle.points);
  traces.push({ type: "scatter3d", mode: "markers+text", legendgroup: cycle.name, showlegend: false, text: numbers,
    x: numbers.map((n) => at(n)[0]), y: numbers.map((n) => at(n)[1]), z: numbers.map((n) => at(n)[2]),
    marker: { color: colors[i % colors.length], size: 4 } });
});
const layout = { title: d.title, margin: { l: 0, r: 0, t: 40, b: 0 },
  scene: { xaxis: { title: d.labels[0] }, yaxis: { title: d.labels[1] }, zaxis: { title: d.labels[2] } } };

const html = `<!doctype html><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>${d.title}</title><script src="https://cdn.plot.ly/plotly-2.35.2.min.js"></script>
<div id="plot" style="width:100vw;height:100vh"></div>
<script>Plotly.newPlot("plot", ${JSON.stringify(traces)}, ${JSON.stringify(layout)}, {responsive: true});</script>`;
fs.writeFileSync(output, html);
console.log("wrote " + output);
