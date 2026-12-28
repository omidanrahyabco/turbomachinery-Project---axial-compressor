const fs = require("fs"),
  meshes = require("./blades.json");
const rows = fs
  .readFileSync("data/geometry.csv", "utf8")
  .trim()
  .split(/\r?\n/)
  .slice(1)
  .map((s) => s.split(","));
fs.mkdirSync("frames", { recursive: true });
function render(name, angle, center, span, first, end, phase = 0) {
  const w = 2400,
    h = 1600,
    scale = w / span;
  const z = new Float32Array(w * h).fill(-Infinity),
    rgb = Buffer.alloc(w * h * 4);
  const ca = Math.cos(angle),
    sa = Math.sin(angle);
  for (let row = first; row < end; row++) {
    const { v, n, f } = meshes[row],
      count = +rows[row][1];
    if (Math.abs(meshes[row].x - rows[row][12]) > 2)
      throw Error("CAD alignment " + row);
    const warm = row % 2,
      color = warm ? [247, 154, 73] : [108, 195, 231];
    const X = [],
      Y = [],
      Z = [],
      L = [];
    for (let blade = 0; blade < count; blade++) {
      const theta =
        (2 * Math.PI * (blade + (warm ? 0 : (phase * count) / 39))) / count;
      const c = Math.cos(theta),
        s = Math.sin(theta);
      for (let k = 0, i = 0; k < v.length; k += 3, i++) {
        const x = v[k] - center,
          y = c * v[k + 1] - s * v[k + 2],
          zz = s * v[k + 1] + c * v[k + 2];
        X[i] = w / 2 + scale * (ca * x + sa * zz);
        Y[i] = h / 2 - scale * y;
        Z[i] = ca * zz - sa * x;
        const ny = c * n[k + 1] - s * n[k + 2],
          nz = s * n[k + 1] + c * n[k + 2];
        const facing = ca * nz - sa * n[k],
          nx = ca * n[k] + sa * nz;
        const spec = Math.max(0, 0.82 * facing + 0.53 * ny - 0.21 * nx);
        L[i] =
          0.18 +
          0.68 * Math.max(0, 0.66 * ny + 0.49 * facing - 0.56 * nx) +
          0.48 * Math.pow(spec, 20) +
          0.29 * (1 - Math.abs(facing)) ** 3 +
          (0.11 * y) / 1400;
      }
      for (let k = 0; k < f.length; k += 3) {
        const a = f[k],
          b = f[k + 1],
          d = f[k + 2],
          x0 = X[a],
          y0 = Y[a];
        const bx = X[b] - x0,
          by = Y[b] - y0,
          dx = X[d] - x0,
          dy = Y[d] - y0,
          det = bx * dy - by * dx;
        if (!det) continue;
        const left = Math.max(0, Math.ceil(Math.min(x0, X[b], X[d]))),
          right = Math.min(w - 1, Math.max(x0, X[b], X[d]));
        const bottom = Math.min(h - 1, Math.max(y0, Y[b], Y[d]));
        for (
          let y = Math.max(0, Math.ceil(Math.min(y0, Y[b], Y[d])));
          y <= bottom;
          y++
        ) {
          for (let x = left; x <= right; x++) {
            const u = ((x - x0) * dy - (y - y0) * dx) / det,
              t = ((y - y0) * bx - (x - x0) * by) / det,
              r = 1 - u - t;
            if (u < 0 || t < 0 || r < 0) continue;
            const i = x + y * w,
              depth = Z[a] * r + Z[b] * u + Z[d] * t;
            if (depth <= z[i]) continue;
            z[i] = depth;
            const lum =
              (L[a] * r + L[b] * u + L[d] * t) *
              (0.79 + 0.21 * Math.min(1, depth / 1100));
            for (let j = 0; j < 3; j++)
              rgb[4 * i + j] = Math.min(
                255,
                Math.max(0, lum * color[j] + Math.max(0, lum - 0.86) * 115 + 8),
              );
            rgb[4 * i + 3] = 255;
          }
        }
      }
    }
  }
  fs.writeFileSync("frames/" + name + ".rgba", rgb);
}
render("full", 0.65, 1480, 4650, 0, 30);
render("back", -0.46, 1630, 4500, 0, 30);
render("detail", 0.35, 1000, 1700, 0, 8);
render("stage", 0.76, 264, 4400, 0, 2);
render("rotor", 1.38, 134, 4500, 0, 1);
render("side", 0.04, 1600, 4400, 0, 30);

for (let i = 0; i < 48; i++) render("spin" + i, 0.76, 264, 4400, 0, 2, i / 48);
for (let i = 0; i < 192; i++)
  render("orbit" + i, 0.88 - (0.99 * i) / 191, 1510, 4600, 0, 30, i / 48);
