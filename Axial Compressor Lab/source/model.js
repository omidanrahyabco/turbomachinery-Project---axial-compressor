import { sites, geometry, keys } from "./points.json";
const mix = (a, b, f) => a.map((v, i) => v + (b[i] - v) * f);
function atSite(site, rpm, trim, pressure) {
  const base = site.data[3000];
  const anchor =
    (base[site.ref][0] - base[0][0]) / (base.at(-1)[0] - base[0][0]);
  const fraction = anchor + (trim / 100) * (trim < 0 ? anchor : 1 - anchor);
  function sample(speed) {
    const line = site.data[speed],
      min = line[0][0],
      max = line.at(-1)[0];
    const target = min + (max - min) * fraction;
    let j = 1;
    while (j < line.length - 1 && line[j][0] < target) j++;
    const a = line[j - 1],
      b = line[j];
    return mix(a, b, (target - a[0]) / (b[0] - a[0]));
  }
  const low = Math.min(3000, Math.floor(rpm / 150) * 150);
  const out = mix(sample(low), sample(low + 150), (rpm - low) / 150);
  const ratio = pressure / site.pressure;
  out[0] *= ratio;
  for (let j = 5; j < out.length; j++)
    if (
      ["p1", "p2", "pt1", "pt2", "rho1", "Re"].includes(
        keys[(j - 5) % keys.length],
      )
    )
      out[j] *= ratio;
  return out;
}
export function solve({ rpm, temp, trim, pressure }) {
  const i = Math.max(
    1,
    sites.findIndex((s) => s.temp >= temp),
  );
  const a = sites[i - 1],
    b = sites[i],
    f = (temp - a.temp) / (b.temp - a.temp);
  const v = mix(
    atSite(a, rpm, trim, pressure),
    atSite(b, rpm, trim, pressure),
    f,
  );
  const gasR = a.gasR + (b.gasR - a.gasR) * f;
  const rows = geometry.map((g, i) => {
    const r = Object.fromEntries(
      keys.map((key, k) => [key, v[5 + i * keys.length + k]]),
    );
    r.rho2 = r.p2 / (gasR * r.T2);
    r.C1 = Math.hypot(r.cx1, r.ct1);
    r.C2 = Math.hypot(r.cx2, r.ct2);
    return { ...g, ...r };
  });
  return {
    rows,
    mass: v[0],
    ratio: rows.at(-1).pt2 / pressure,
    eff: v[2],
    poly: v[3],
    work: v[4] / 1000,
  };
}
