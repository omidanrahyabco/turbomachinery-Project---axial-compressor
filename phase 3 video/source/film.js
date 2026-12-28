const canvas = document.querySelector("canvas"),
  c = canvas.getContext("2d", { alpha: false });
const bg = "#081421",
  white = "#eff6ff",
  cyan = "#64dcff",
  orange = "#ffb365",
  red = "#ff6969",
  green = "#79ebbe",
  muted = "#a6bbcf",
  grid = "#263c50";
const tau = Math.PI * 2,
  clamp = (x) => Math.min(1, Math.max(0, x)),
  ease = (x) => clamp(x) ** 2 * (3 - 2 * clamp(x));
function text(
  s,
  x,
  y,
  size = 32,
  color = white,
  weight = 500,
  align = "left",
  width = 1800,
) {
  c.font = weight + " " + size + "px Segoe UI, Arial";
  c.fillStyle = color;
  c.textAlign = align;
  c.fillText(s, x, y, Math.min(width, align === "left" ? 1870 - x : 1800));
}
function line(x, y, X, Y, color = grid, w = 2) {
  c.beginPath();
  c.moveTo(x, y);
  c.lineTo(X, Y);
  c.strokeStyle = color;
  c.lineWidth = w;
  c.stroke();
}
function dot(x, y, r, color) {
  c.beginPath();
  c.arc(x, y, r, 0, tau);
  c.fillStyle = color;
  c.fill();
}
function arrow(x, y, X, Y, col, w = 6) {
  const a = Math.atan2(Y - y, X - x);
  line(x, y, X, Y, col, w);
  for (const b of [a + 0.48, a - 0.48])
    line(X, Y, X - 19 * Math.cos(b), Y - 19 * Math.sin(b), col, w);
}
const ramp = ["#4886ff", "#37c6f4", "#53ddbd", "#ffcd61", "#fa6447"];
function gradient(x, X) {
  const g = c.createLinearGradient(x, 0, X, 0);
  ramp.forEach((v, i) => g.addColorStop(i / 4, v));
  return g;
}
function ruler(x, y, w, low, high, progress) {
  c.fillStyle = gradient(x, x + w);
  c.fillRect(x, y, w, 19);
  dot(x + w * progress, y + 9, 14, white);
  text(low, x, y + 61, 29, cyan);
  text(high, x + w, y + 61, 29, orange, 500, "right");
}
const cache = new Map();
async function loadFrame(name) {
  if (!cache.has(name)) {
    const img = new Image();
    img.src = "frames/" + name + ".jpg";
    await img.decode();
    if (cache.size > 8) cache.delete(cache.keys().next().value);
    cache.set(name, img);
  }
}
async function cad(name, x, y, w) {
  await loadFrame(name);
  c.drawImage(cache.get(name), x, y, w, (w * 2) / 3);
}
function notes(items, x = 1270) {
  items.forEach(([value, label, col], i) => {
    const y = 340 + i * 194;
    text(value, x, y, 56, col || cyan, 650, "left", 550);
    text(label, x, y + 50, 31, muted, 450, "left", 550);
    if (i < items.length - 1) line(x, y + 88, 1820, y + 88);
  });
}
function heading(section, title, caption) {
  text(section.toUpperCase(), 92, 82, 26, cyan, 700);
  text("M701JAC    /    AXIAL COMPRESSOR", 1828, 82, 25, muted, 600, "right");
  text(title, 88, 175, 68, white, 650);
  line(92, 901, 1828, 901);
  text(caption, 92, 980, 38, white, 500, "left", 1720);
}
function chart(values, min, max, unit, p, labels, limit) {
  const base = 766,
    top = 302,
    X = (i) => 160 + (i * 975) / (values.length - 1),
    Y = (v) => base - ((v - min) / (max - min)) * (base - top);
  text(unit, 115, 254, 29, muted, 600);
  for (let i = 0; i <= 4; i++) {
    const v = min + (i * (max - min)) / 4;
    line(160, Y(v), 1160, Y(v));
    text(String(+v.toFixed(2)), 137, Y(v) + 9, 25, muted, 500, "right");
  }
  if (limit) {
    line(160, Y(limit), 1160, Y(limit), red, 3);
    text("M = 1", 1155, Y(limit) - 14, 25, red, 600, "right");
  }
  const progress = p * (values.length - 1);
  values.forEach((v, i) => {
    const x = X(i),
      y = Y(v);
    text(labels[i], x, 818, 25, muted, 500, "center");
    if (i > progress) return;
    if (i < values.length - 1) {
      const f = clamp(progress - i);
      line(
        x,
        y,
        x + (X(i + 1) - x) * f,
        y + (Y(values[i + 1]) - y) * f,
        gradient(160, 1135),
        7,
      );
    }
    dot(x, y, 9, limit && v > limit ? red : cyan);
  });
  const i = Math.floor(progress),
    v = values[i] + (progress - i) * ((values[i + 1] ?? values[i]) - values[i]);
  dot(X(progress), Y(v), 13, white);
}
function bladeSection(x, y, scale, index, color) {
  c.save();
  c.translate(x, y);
  c.scale(scale, -scale);
  const row = model.geometry[index],
    mid = (+row.x_in + +row.x_out) / 2;
  c.beginPath();
  for (const [[a, b], [d, e]] of model.sections[index]) {
    c.moveTo(a - mid, b);
    c.lineTo(d - mid, e);
  }
  c.strokeStyle = color;
  c.lineWidth = 4 / scale;
  c.lineCap = "round";
  c.stroke();
  c.restore();
}
function cascade(t, pressure) {
  const x = 95,
    y = 270,
    w = 1090,
    h = 492;
  c.save();
  c.beginPath();
  c.rect(x, y, w, h);
  c.clip();
  if (pressure) {
    c.fillStyle = gradient(x, x + w);
    c.globalAlpha = 0.36;
    c.fillRect(x, y, w, h);
    c.globalAlpha = 1;
  }
  // Approximate absolute motion using row velocities, with 1.82 px per mm.
  for (let i = 0; i < 95; i++) {
    const dx = (i * 117 + t * 190 * 1.82) % w;
    const xx = x + dx;
    const turn = clamp((dx - 100) / 320) - clamp((dx - 630) / 345);
    const lift =
      0.54 * dx +
      0.54 *
        (160 * clamp((dx - 100) / 320) ** 2 +
          Math.max(0, dx - 420) -
          172.5 * clamp((dx - 630) / 345) ** 2 -
          Math.max(0, dx - 975));
    const yy = y + ((i * 73 - lift + 3 * h) % h);
    line(xx, yy, xx + 16, yy - 16 * (0.54 + 0.54 * turn), "#c8ebffc0", 2);
  }
  for (let i = -3; i <= 3; i++) {
    bladeSection(
      360,
      510 + i * 318 - ((t * 339.583531 * 1.82) % 318),
      1.82,
      0,
      cyan,
    );
    bladeSection(905, 510 + i * 302, 1.82, 1, orange);
  }
  c.restore();
  text("R1    /    ROTOR", 250, 249, 28, cyan, 650);
  text("S1    /    STATOR", 782, 249, 28, orange, 650);
}
function triangle(row, k, x, y, t) {
  const scale = 1.36,
    dx = row["cx" + k] * scale,
    dy = row["ct" + k] * scale,
    u = row.U * scale;
  const a = ease(t / 1.2),
    b = ease((t - 1) / 1.2),
    d = ease((t - 2) / 1.2);
  if (a > 0.05) arrow(x, y, x + dx * a, y + (u - dy) * a, orange);
  if (b > 0.05) arrow(x + dx, y + u - dy, x + dx, y + u - dy - u * b, green);
  if (d > 0.05) arrow(x, y, x + dx * d, y - dy * d, cyan);
  text("W", x + 92, y + (u - dy) * 0.53 + 28, 34, orange, 700);
  text("U", x + dx + 20, y + u / 2 - dy, 34, green, 700);
  text("C", x + 95, y - dy * 0.54 - 18, 34, cyan, 700);
  text(k === 1 ? "Rotor inlet" : "Rotor exit", x, 870, 32, muted, 600);
}
function map(t) {
  const left = 160,
    right = 1130,
    top = 290,
    bottom = 788;
  const boundary = (y) => 260 + 475 * ((bottom - y) / 498) ** 0.78;
  text("Total pressure ratio", left, 246, 29, muted);
  text("Corrected mass flow  →", right, 849, 29, muted, 500, "right");
  for (let i = 0; i <= 5; i++) line(left, top + i * 99, right, top + i * 99);
  line(left, top, left, bottom, muted);
  line(left, bottom, right, bottom, muted);
  c.save();
  c.beginPath();
  c.moveTo(right, top);
  for (let y = top; y <= bottom; y++) c.lineTo(boundary(y), y);
  c.lineTo(right, bottom);
  c.closePath();
  c.clip();
  for (let k = 0; k < 5; k++) {
    const y = 690 - 85 * k,
      x = boundary(y);
    c.beginPath();
    c.moveTo(x, y);
    c.bezierCurveTo(x + 175, y + 12, x + 338, y + 32, x + 390, y + 184);
    c.strokeStyle = cyan;
    c.lineWidth = 4;
    c.stroke();
  }
  for (let k = 0; k < 5; k++) {
    c.beginPath();
    c.ellipse(
      764,
      493,
      105 + k * 68,
      52 + 33 * k,
      -0.67,
      0,
      tau * ease((t - 0.25 * k) / 3),
    );
    c.strokeStyle = green;
    c.lineWidth = 3;
    c.stroke();
  }
  c.restore();
  for (let y = top; y < bottom; y++)
    line(boundary(y), y, boundary(y + 1), y + 1, red, 6);
  text("Surge line", 310, 395, 35, red, 650);
  text("Unstable side", 231, 508, 28, muted);
  const p = ease((t - 3) / 5),
    x = 850 - (850 - boundary(520) - 28) * p;
  dot(x, 520, 17, white);
  dot(x, 520, 10, orange);
  text("Operating point", x + 12, 570, 28, white);
}
function stall(t) {
  const x = 609,
    y = 541,
    r = 291;
  for (let i = 0; i < 39; i++) {
    const a = (i * tau) / 39 + (t * tau) / 4;
    c.save();
    c.translate(x, y);
    c.rotate(a);
    c.beginPath();
    c.moveTo(153, 0);
    c.quadraticCurveTo(240, -44, 284, -10);
    c.strokeStyle = cyan;
    c.lineWidth = 8;
    c.stroke();
    c.restore();
  }
  for (const radius of [147, 300]) {
    c.beginPath();
    c.arc(x, y, radius, 0, tau);
    c.lineWidth = 5;
    c.strokeStyle = muted;
    c.stroke();
  }
  const a = (t * tau) / 8;
  c.beginPath();
  c.arc(x, y, 224, a - 0.52, a + 0.52);
  c.strokeStyle = "#ff5458ba";
  c.lineWidth = 146;
  c.stroke();
  dot(x + 225 * Math.cos(a), y + 225 * Math.sin(a), 12, white);
  text("R1", x, y, 49, white, 650, "center");
  text("Inlet view", x, y + 45, 26, muted, 500, "center");
  text("Stall cell", 978, 390, 34, red, 650);
  line(959, 400, x + 225 * Math.cos(a), y + 225 * Math.sin(a), red, 2);
}
function surge(t) {
  const front = 12 - 13 * ease((t - 3) / 5),
    recover = ease((t - 13) / 5);
  const flow = 1 - 2 * ease((t - 6) / 3) + 2 * recover;
  const state =
    t < 3
      ? "Rear rows stall"
      : t < 8
        ? "Blockage spreads upstream"
        : t < 15
          ? "Deep surge reverses flow"
          : "Forward flow recovers";
  text(state, 95, 278, 45, t < 15 ? red : green, 650);
  text(
    "SIDE VIEW    /    ONE POSSIBLE SEQUENCE",
    1825,
    272,
    26,
    muted,
    600,
    "right",
  );
  for (let i = 0; i < 15; i++) {
    const x = 222 + i * 98,
      h = 175 - 6 * i;
    const blocked = i >= Math.min(12, front) && recover < 0.7;
    c.fillStyle = blocked ? "#602b39" : "#12354c";
    c.fillRect(x, 540 - h, 95, 2 * h);
    for (const offset of [20, 65])
      line(
        x + offset,
        550 - h,
        x + offset + (offset === 20 ? 17 : -17),
        530 + h,
        blocked ? red : offset === 20 ? cyan : orange,
        8,
      );
    text(i + 1, x + 47, 760, 28, blocked ? red : white, 650, "center");
  }
  for (let i = 0; i < 9; i++) {
    const x = 186 + i * 185;
    if (Math.abs(flow) > 0.12)
      arrow(x + 58 - 55 * flow, 540, x + 58 + 55 * flow, 540, white, 7);
  }
  text("INLET", 96, 483, 25, muted);
  text("EXIT", 1731, 483, 25, muted);
  text("Stage", 102, 760, 27, muted);
  const x = 978 + flow * 645;
  line(330, 831, 1626, 831, grid, 7);
  line(978, 812, 978, 850, white, 3);
  if (Math.abs(flow) > 0.03)
    arrow(978, 831, x, 831, flow < 0 ? red : green, 10);
  text("Reverse", 164, 842, 29, red);
  text("Forward", 1660, 842, 29, green);
}
// Integrate the tabulated axial velocities along the annulus in millimetres.
// One screen second represents 2 ms at the design point.
let passage;
function buildPassage() {
  const stations = [];
  for (const [i, g] of model.geometry.entries()) {
    const row = model.rows_iso[i + 1];
    for (const [side, k] of [
      ["in", 1],
      ["out", 2],
    ]) {
      stations.push({
        x: +g["x_" + side],
        hub: +g["hub_" + side],
        tip: +g["tip_" + side],
        velocity: +row["cx" + k],
        pressure: +row["pt" + k] / 1e5,
        temp: +row["Tt" + k],
      });
    }
  }
  stations.unshift({ ...stations[0], x: -1400 });
  stations.push({ ...stations.at(-1), x: 4600 });
  let clock = 0;
  for (let i = 0; i < stations.length; i++) {
    const a = stations[i - 1],
      b = stations[i];
    if (i) clock += (b.x - a.x) / (a.velocity + b.velocity);
    b.time = clock;
  }
  return stations;
}
function interpolateRow(key, value) {
  const j = passage.findIndex((s) => s[key] >= value);
  if (j < 1) return j === 0 ? passage[0] : passage.at(-1);
  const a = passage[j - 1],
    b = passage[j],
    f = (value - a[key]) / (b[key] - a[key]);
  const out = {};
  for (const field in a) out[field] = a[field] + (b[field] - a[field]) * f;
  return out;
}
async function airflow(t, close) {
  passage ??= buildPassage();
  const frame = Math.round(t * 24) % 240,
    name = "flow" + frame;
  const scale = close ? 0.418 : 0.24,
    radiusScale = close ? 0.79 : scale;
  const X = (x) => 960 + (x - 1600) * scale;
  const Y = (r, side) =>
    close ? 531 - (r - 1081) * radiusScale : 551 - side * r * scale;
  const sides = close ? [1] : [1, -1];
  const start = X(46),
    end = X(3219);
  c.save();
  c.beginPath();
  c.rect(80, 205, 1760, 672);
  c.clip();
  if (close) {
    await cad(name, -3000, 0, 10);
    c.globalAlpha = 0.56;
    c.drawImage(
      cache.get(name),
      X(-600),
      Y(4400 / 3, 1),
      4400 * scale,
      ((4400 * 2) / 3) * radiusScale,
    );
    c.globalAlpha = 1;
  } else {
    await cad(name, X(-600), 551 - (4400 * scale) / 3, 4400 * scale);
  }
  for (const side of sides) {
    const path = (key, reverse) => {
      for (const s of reverse ? [...passage].reverse() : passage)
        c.lineTo(X(s.x), Y(s[key], side));
    };
    if (close) {
      c.beginPath();
      path("hub", false);
      c.lineTo(1930, 900);
      c.lineTo(0, 900);
      c.closePath();
      c.fillStyle = bg;
      c.fill();
    }
    c.beginPath();
    path("tip", false);
    path("hub", true);
    c.closePath();
    c.fillStyle = "#04152285";
    c.fill();
    for (const key of ["hub", "tip"]) {
      c.beginPath();
      path(key, false);
      c.strokeStyle = "#94b8d7";
      c.lineWidth = 2;
      c.stroke();
    }

    const count = close ? 630 : 420;
    c.globalCompositeOperation = "source-over";
    for (let i = 0; i < count; i++) {
      const travel = passage.at(-1).time;
      const age = (i * 0.618033989 * travel + t) % travel;
      const s = interpolateRow("time", age),
        prior = interpolateRow("time", Math.max(0, age - 0.105));
      const span = 0.04 + 0.92 * ((i * 0.41421356) % 1);
      const y = (a) => Y(a.hub + (a.tip - a.hub) * span, side);
      const v = clamp((s.temp - 288) / 481);
      const hue = 201 - 181 * v;
      line(
        X(prior.x),
        y(prior),
        X(s.x),
        y(s),
        "hsla(" + hue + ",95%,60%,.62)",
        close ? 2.5 : 1.8,
      );
      dot(X(s.x), y(s), close ? 2.6 : 1.9, "hsla(" + hue + ",95%,72%,.95)");
    }
    c.globalCompositeOperation = "source-over";
  }
  c.restore();
  if (close) {
    text("Inlet", start, 250, 31, cyan, 650);
    text("Discharge", end, 250, 31, orange, 650, "right");
    for (let j = 0; j < 15; j++) {
      const x = X(
        (+model.geometry[2 * j].x_in + +model.geometry[2 * j + 1].x_out) / 2,
      );
      line(x, 793, x, 805, muted, 2);
      text(j + 1, x, 840, 22, muted, 550, "center");
    }
    text("Stage", 104, 840, 25, muted);
    text("Radial scale enlarged", 1790, 760, 26, muted, 500, "right");
  } else {
    text("INLET", 110, 483, 28, cyan, 700);
    text("288 K", 110, 540, 44, white, 600);
    arrow(110, 593, 430, 593, cyan, 6);
    text("DISCHARGE", 1780, 483, 28, orange, 700, "right");
    text("769 K", 1780, 540, 44, white, 600, "right");
    arrow(1490, 593, 1780, 593, orange, 6);
    c.fillStyle = "#061320e6";
    c.fillRect(750, 501, 420, 111);
    text("Total temperature", 960, 552, 26, white, 600, "center");
    c.fillStyle = gradient(786, 1134);
    c.fillRect(786, 575, 348, 9);
  }
}

window.seek = async function (time) {
  const elapsed = time,
    speedScene = time >= 100 && time < 110;
  if (time >= 110) time -= 10;
  const slot = Math.floor(time / 10);
  const scene = speedScene
      ? 17
      : [0, 1, 8, 2, 3, 4, 5, 6, 7, 9, 10, 11, 12, 13, 14, 15, 16][slot],
    t = time % 10,
    p = ease(t / 7),
    frame = Math.round(t * 24);
  const rows = model.rows_iso,
    rotors = rows.filter((r) => r.row.startsWith("R")),
    stators = rows.filter((r) => r.row.startsWith("S"));
  const stages = stators.map((r, i) => i + 1);
  c.fillStyle = bg;
  c.fillRect(0, 0, 1920, 1080);
  c.save();
  if (scene !== 0 && scene !== 13 && scene !== 12)
    c.globalAlpha = Math.min(1, t * 4 + 0.12, (10 - t) * 4 + 0.12);
  switch (scene) {
    case 0:
    case 16: {
      await cad(
        scene === 0 ? "full" : "back",
        844 - 22 * p,
        174,
        1080 + 35 * p,
      );
      text("AMIRKABIR UNIVERSITY OF TECHNOLOGY", 85, 101, 33, cyan, 700);
      text("Tehran Polytechnic    /    Turbomachinery", 85, 155, 32, muted);
      text("How an Axial", 80, 339, 73, white, 700);
      text("Compressor Works", 80, 429, 70, white, 700);
      text("Mitsubishi Power M701JAC", 85, 518, 45, orange, 600);
      text("Alireza Bayati   ·   Melika Bali", 85, 725, 42, white, 600);
      text("Supervisor   /   Dr. Nader Montazerin", 85, 793, 33, muted);
      text("28 December 2026", 85, 964, 31, cyan, 700);
      text("15 stages    /    3,000 rpm", 1830, 959, 27, muted, 500, "right");
      break;
    }
    case 1:
      await cad("spin" + ((frame * 6) % 48), 55, 180, 980);
      heading(
        "Inside the compressor",
        "A rotor and a stator form one stage",
        "The moving blades add energy to the air. The fixed vanes turn it toward the next rotor.",
      );
      notes([
        ["39 rotor blades", "R1 rotates at 3,000 rpm"],
        ["41 stator vanes", "S1 stays fixed", orange],
        ["15 stages", "4,214 blades and vanes in total"],
      ]);
      text(
        "Rotor speed    /    3,000 rpm shown at 4.62 rpm    /    650× slower",
        98,
        866,
        28,
        muted,
      );
      break;
    case 2: {
      heading(
        "Pressure rise    /    From inlet to outlet",
        "Pressure builds across 15 stages",
        "After the inlet, each point marks a stator exit. The full compressor multiplies inlet total pressure by 25.",
      );
      const values = [1.01325, ...stators.map((r) => r.pt2 / 1e5)];
      chart(values, 0, 28, "Total pressure  /  bar", p, ["In", ...stages]);
      notes([
        ["1.013 bar", "Compressor inlet"],
        ["1.468 bar", "Stage 1 exit"],
        ["25.331 bar", "Stage 15 exit", orange],
      ]);
      break;
    }
    case 3:
      heading(
        "Blade sections    /    1,000× slower",
        "Blade curvature guides the flow",
        "Air meets the blade at a slight angle and leaves in a direction set largely by its curvature.",
      );
      cascade(t, false);
      notes([
        ["50.32°  →  30.84°", "Rotor metal angles, magnitudes"],
        ["50.72°  →  35.49°", "Relative flow angles, magnitudes", orange],
        ["0.40°  /  4.66°", "Incidence and deviation"],
      ]);
      arrow(115, 824, 1060, 824, white, 4);
      text("Axial direction", 570, 871, 27, muted, 500, "center");
      break;
    case 4:
      heading(
        "R1    /    Velocity triangles",
        "How the rotor adds energy",
        "The blades turn the air in the direction of rotation. More swirl means more work at a fixed blade speed.",
      );
      triangle(rotors[0], 1, 159, 512, t);
      triangle(rotors[0], 2, 714, 540, t - 1.4);
      notes([
        ["C = W + U", "Absolute = relative + blade velocity"],
        ["101.8 → 208.1 m/s", "Tangential component of C", orange],
        ["36.11 kJ/kg", "U × ΔCθ at 339.6 m/s", green],
      ]);
      break;
    case 5:
      heading(
        "Stage 1    /    Diffusion    /    1,000× slower",
        "Slower flow raises static pressure",
        "As the stator slows the air, static pressure rises. Friction causes a small drop in total pressure.",
      );
      cascade(t, true);
      ruler(99, 791, 1080, "0.743 bar", "1.126 bar", p);
      notes([
        ["307 → 226 m/s", "Rotor relative speed"],
        ["278 → 218 m/s", "Stator absolute speed", orange],
        ["0.958 bar", "Static pressure between rows", green],
      ]);
      break;
    case 6:
      heading(
        "Flow speed    /    Rotor inlet",
        "Where does the flow become transonic?",
        "Only R1 and R2 exceed Mach 1 at the tip inlet. Local speeds can vary along each blade.",
      );
      chart(
        rotors.map((r) => +r.Mtip),
        0.5,
        1.3,
        "Relative tip Mach number",
        p,
        stages,
        1,
      );
      notes([
        ["R1   /   1.204", "Transonic front stage", red],
        ["R2   /   1.050", "Supersonic tip inflow", orange],
        ["R3   /   0.956", "Subsonic tip inflow through R15"],
      ]);
      break;
    case 7:
      heading(
        "Heat and work",
        "Compression heats the air",
        "The shaft supplies energy to the air. As the air gains enthalpy, its total temperature rises.",
      );
      chart(
        [288.15, ...stators.map((r) => +r.Tt2)],
        250,
        850,
        "Total temperature  /  K",
        p,
        ["In", ...stages],
      );
      notes([
        ["288.15 → 769.31 K", "Inlet to discharge"],
        ["90.94%", "Polytropic efficiency"],
        ["374.62 MW", "Compressor power   ṁ Δh₀", orange],
      ]);
      break;
    case 8:
    case 9: {
      const close = scene === 9;
      heading(
        "Air and shaft    /    500× slower    /    3,000 rpm shown at 6 rpm",
        close
          ? "Why does the passage narrow?"
          : "Follow the air through all 15 stages",
        close
          ? "As density rises, the same mass of air can pass through a smaller area at a similar axial speed."
          : "Air enters on the left. Each rotor adds energy, so the air gets hotter as it travels downstream.",
      );
      await airflow(t, close);
      break;
    }
    case 17: {
      heading(
        "Compressor performance    /    Estimated speed lines",
        "How speed changes the operating range",
        "Follow one line to see how pressure ratio changes with air flow at a fixed shaft speed.",
      );
      const X = (m) => 160 + (m - 530) * 3.8,
        Y = (r) => 775 - r * 12.4;
      text("Pressure ratio", 123, 248, 28, muted);
      for (let v = 0; v <= 40; v += 10) {
        line(160, Y(v), 1170, Y(v));
        text(v, 134, Y(v) + 9, 26, muted, 500, "right");
      }
      for (let m = 550; m <= 790; m += 50)
        text(m, X(m), 816, 26, muted, 500, "center");
      text("Corrected air flow  /  kg/s", 1170, 867, 27, muted, 500, "right");
      const colors = [muted, cyan, green, orange, red];
      [2550, 2700, 2850, 3000, 3150].forEach((rpm, i) => {
        const points = model.speedlines.filter(
          (r) => r.point === "iso" && +r.rpm === rpm,
        );
        const n = Math.ceil(ease((t - i * 0.65) / 4) * points.length);
        for (let j = 0; j < n; j++) {
          const r = points[j],
            q = points[j - 1];
          if (q)
            line(
              X(q.corrected_mdot),
              Y(q.PR),
              X(r.corrected_mdot),
              Y(r.PR),
              colors[i],
              5,
            );
          dot(X(r.corrected_mdot), Y(r.PR), 5, colors[i]);
        }
        line(1300, 345 + i * 96, 1375, 345 + i * 96, colors[i], 7);
        text(
          rpm.toLocaleString("en-US") + " rpm",
          1410,
          357 + i * 96,
          39,
          colors[i],
          600,
        );
      });
      break;
    }
    case 10:
      heading(
        "Characteristic map    /    Schematic",
        "The surge line bounds the operating region",
        "As flow decreases, the operating point approaches surge. Green efficiency contours stop at the red line.",
      );
      map(t);
      notes([
        ["Speed lines", "Each curve holds corrected speed fixed"],
        ["Efficiency contours", "Equal efficiency along each loop", green],
        ["Surge boundary", "Illustrative, unmeasured limit", red],
      ]);
      break;
    case 11:
      heading(
        "Rotating stall    /    Front view    /    200× slower",
        "Rotating stall stays local",
        "A patch of stalled passages travels around the annulus while the compressor still delivers air.",
      );
      stall(t);
      notes([
        ["Local blockage", "Red marks a stalled sector", red],
        ["½ rotor speed", "Illustrative cell speed", orange],
        ["Net flow forward", "Other passages still carry air", green],
      ]);
      break;
    case 12:
    case 13: {
      const s = time - 120;
      heading(
        "Deep surge    /    Schematic sequence",
        "Surge affects the entire compression system",
        s < 7
          ? "In this example, stages 13–15 stall first. The disturbance then travels toward the inlet."
          : s < 15
            ? "As compressor pressure rise collapses, downstream pressure drives air back toward the inlet."
            : "Downstream pressure falls. Forward flow resumes and the cycle can repeat.",
      );
      surge(s);
      break;
    }
    case 14: {
      heading(
        "Inlet conditions",
        "Hotter inlet air reduces turbine output",
        "Warmer air is less dense. At the same volume flow, the compressor takes in less mass each second.",
      );
      const cases = model.performance_summary;
      const labels = ["ISO", "Tehran annual", "Tehran hot", "Tehran cold"];
      cases.forEach((r, i) => {
        const y = 325 + i * 143;
        text(labels[i], 100, y + 43, 33, white, 600);
        c.fillStyle = i === 2 ? orange : cyan;
        c.fillRect(390, y, r.P_MW * 1.53 * ease((t - i * 0.4) / 4), 53);
        text(Number(r.P_MW).toFixed(1) + " MW", 1120, y + 43, 31, white);
      });
      notes(
        [
          ["744.6 kg/s", "ISO air flow"],
          ["591.7 kg/s", "Tehran hot air flow", orange],
          ["22.90", "Tehran hot pressure ratio"],
        ],
        1370,
      );
      break;
    }
    case 15:
      await cad("back", 10 - 40 * p, 190, 1060 + 45 * p);
      heading(
        "The gas turbine    /    Shared shaft",
        "From compressor work to turbine output",
        "The turbine turns the compressor shaft. The remaining power can drive a generator.",
      );
      notes([
        ["25 : 1", "Total pressure ratio"],
        ["374.62 MW", "Compressor shaft demand", orange],
        ["448 MW", "Gas turbine net output", green],
      ]);
      break;
  }
  c.restore();
  c.fillStyle = cyan;
  c.fillRect(0, 1074, (1920 * elapsed) / 178, 6);
};
