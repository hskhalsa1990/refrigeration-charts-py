// TypeScript (types only, so Node 22.6+ runs it directly with --experimental-strip-types,
// or compile with tsc). The typed version of ../javascript/dome_svg.js. Author: H. S. Khalsa
//   node --experimental-strip-types dome_svg.ts dome.json dome.svg
import { readFileSync, writeFileSync } from "node:fs";

export type Point3 = [number, number, number];
export interface Dome {
  fluid: string;
  axes: [string, string, string];
  liquid: Point3[];
  vapour: Point3[];
}

export function bounds(points: Point3[]): { lo: Point3; hi: Point3 } {
  const lo: Point3 = [Infinity, Infinity, Infinity];
  const hi: Point3 = [-Infinity, -Infinity, -Infinity];
  for (const p of points) {
    for (let i = 0; i < 3; i++) {
      lo[i] = Math.min(lo[i], p[i]);
      hi[i] = Math.max(hi[i], p[i]);
    }
  }
  return { lo, hi };
}

export function domeToSvg(d: Dome): string {
  const { lo, hi } = bounds(d.liquid.concat(d.vapour));
  const norm = (p: Point3): Point3 =>
    [0, 1, 2].map((i) => (p[i] - lo[i]) / (hi[i] - lo[i] || 1)) as Point3;
  const a = Math.PI / 6;
  const proj = (p: Point3): string => {
    const [x, y, z] = norm(p);
    const px = 450 + 300 * (x - y) * Math.cos(a);
    const py = 480 - 300 * ((x + y) * Math.sin(a) + z * 1.1);
    return `${px.toFixed(1)},${py.toFixed(1)}`;
  };
  const line = (pts: Point3[], colour: string): string =>
    `<polyline fill="none" stroke="${colour}" stroke-width="2" points="${pts.map(proj).join(" ")}"/>`;
  let body = line(d.liquid, "#1f77b4") + line(d.vapour, "#d62728");
  for (let i = 0; i < d.liquid.length; i += 6) {
    body += `<polyline fill="none" stroke="#bbb" points="${proj(d.liquid[i])} ${proj(d.vapour[i])}"/>`;
  }
  return `<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 900 600">` +
    `<text x="20" y="30" font-family="sans-serif">${d.fluid}: ${d.axes.join(" / ")}</text>${body}</svg>`;
}

if (process.argv[1] && process.argv[1].endsWith("dome_svg.ts")) {
  const dome: Dome = JSON.parse(readFileSync(process.argv[2], "utf8"));
  writeFileSync(process.argv[3], domeToSvg(dome));
  console.log("wrote", process.argv[3]);
}
