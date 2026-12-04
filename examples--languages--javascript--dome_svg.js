// Node.js, no dependencies: turn the JSON of diagram3d.export_json into an
// isometric SVG of the 3D dome.   node dome_svg.js dome.json dome.svg   Author: H. S. Khalsa
const fs = require("fs");
const d = JSON.parse(fs.readFileSync(process.argv[2], "utf8"));
const all = d.liquid.concat(d.vapour);
const lo = [0, 1, 2].map(i => Math.min(...all.map(p => p[i])));
const hi = [0, 1, 2].map(i => Math.max(...all.map(p => p[i])));
const norm = p => p.map((v, i) => (v - lo[i]) / ((hi[i] - lo[i]) || 1));
const proj = p => { const [x, y, z] = norm(p), a = Math.PI / 6;
  return [450 + 300 * (x - y) * Math.cos(a), 480 - 300 * ((x + y) * Math.sin(a) + z * 1.1)]; };
const path = (pts, c) => `<polyline fill="none" stroke="${c}" stroke-width="2" points="` +
  pts.map(p => proj(p).map(v => v.toFixed(1)).join(",")).join(" ") + `"/>`;
let body = path(d.liquid, "#1f77b4") + path(d.vapour, "#d62728");
for (let i = 0; i < d.liquid.length; i += 6)
  body += `<polyline fill="none" stroke="#bbb" points="${proj(d.liquid[i])} ${proj(d.vapour[i])}"/>`;
fs.writeFileSync(process.argv[3], `<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 900 600">` +
  `<text x="20" y="30" font-family="sans-serif">${d.fluid}: ${d.axes.join(" / ")}</text>${body}</svg>`);
console.log("wrote", process.argv[3]);
