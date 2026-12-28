import { createViewer } from "./viewer.js";
import { solve } from "./model.js";
import { sites } from "./points.json";
const $ = (id) => document.getElementById(id);
const f = (v, d = 2) =>
  v.toLocaleString("en-US", {
    minimumFractionDigits: d,
    maximumFractionDigits: d,
  });
const state = { rpm: 3000, temp: 15, trim: 0, pressure: 101325 };
let stage = 0,
  tab = 0,
  station = 0,
  blade = 0,
  result;
const logo = $("logo").getContext("2d");
logo.translate(50, 50);
for (let i = 0; i < 14; i++) {
  logo.rotate(Math.PI / 7);
  logo.beginPath();
  logo.moveTo(13, 0);
  logo.quadraticCurveTo(30, -17, 47, -10);
  logo.lineTo(46, 1);
  logo.fillStyle = i < 4 ? "#ffb374" : "#69d6ff";
  logo.fill();
}
function choose(n) {
  stage = (n + 15) % 15;
  render();
}
const viewer = createViewer($("view"), choose);
for (let i = 0; i < 15; i++) {
  const b = document.createElement("button");
  b.textContent = String(i + 1).padStart(2, "0");
  b.onclick = () => choose(i);
  $("stages").append(b);
}
$("prev").onclick = () => choose(stage - 1);
$("next").onclick = () => choose(stage + 1);
for (const id of ["side", "front", "home"])
  $(id).onclick = () => viewer.focus(id);
for (const id of ["solo", "play", "cut", "flow"])
  $(id).onclick = () => {
    const active = viewer.toggle(id);
    $(id).classList.toggle("active", active);
    if (id === "play") $(id).textContent = active ? "Ⅱ Pause" : "▶ Run";
  };
const controls = [
  ["rpm", "Shaft speed", 2700, 3150, 1, "rpm"],
  ["temp", "Inlet temperature", -5, 38.9, 0.1, "°C"],
  ["trim", "Flow trim", -100, 100, 1, "%"],
];
function set(key, value) {
  state[key] = value;
  $("preset").value = "custom";
  render();
}
for (const [key, title, min, max, step, unit] of controls) {
  const box = document.createElement("div");
  box.className = "control";
  box.innerHTML =
    '<div class="tag">' +
    title +
    '</div><div class="flex"><canvas class="dial" width="140" height="140"></canvas><div><input aria-label="' +
    title +
    '" type="number"> <small>' +
    unit +
    '</small></div></div><input aria-label="' +
    title +
    ' slider" type="range">';
  $("controls").append(box);
  const [num, range] = box.querySelectorAll("input"),
    dial = box.querySelector("canvas");
  for (const input of [num, range]) Object.assign(input, { min, max, step });
  range.oninput = () => set(key, +range.value);
  num.onchange = () => {
    range.value = num.value || state[key];
    set(key, +range.value);
  };
  num.onkeydown = (e) => {
    if (e.key === "Enter") num.blur();
  };
  let start;
  dial.onpointerdown = (e) => {
    start = [e.clientY, state[key]];
    dial.setPointerCapture(e.pointerId);
  };
  dial.onpointermove = (e) => {
    if (dial.hasPointerCapture(e.pointerId)) {
      range.value = start[1] + ((start[0] - e.clientY) * (max - min)) / 170;
      range.oninput();
    }
  };
  box.sync = () => {
    range.value = num.value = state[key];
    const ctx = dial.getContext("2d"),
      angle = 0.75 * Math.PI,
      end = angle + (1.5 * Math.PI * (state[key] - min)) / (max - min);
    ctx.clearRect(0, 0, 140, 140);
    function arc(r, a, b, col, w) {
      ctx.beginPath();
      ctx.arc(70, 70, r, a, b);
      ctx.strokeStyle = col;
      ctx.lineWidth = w;
      ctx.stroke();
    }
    arc(56, angle, 2.25 * Math.PI, "#354557", 7);
    arc(56, angle, end, "#69d6ff", 7);
    arc(33, 0, Math.PI * 2, "#203248", 23);
    ctx.beginPath();
    ctx.moveTo(70 + 19 * Math.cos(end), 70 + 19 * Math.sin(end));
    ctx.lineTo(70 + 43 * Math.cos(end), 70 + 43 * Math.sin(end));
    ctx.lineWidth = 6;
    ctx.strokeStyle = "#f2f9ff";
    ctx.stroke();
  };
}
const pressure = document.createElement("input");
Object.assign(pressure, {
  type: "number",
  min: 80,
  max: 105,
  step: 0.001,
  title: "Inlet total pressure in kPa",
});
pressure.style = "font-size:15px;width:92px";
pressure.setAttribute("aria-label", "Inlet total pressure in kPa");
$("preset").after(pressure);
pressure.insertAdjacentHTML("afterend", "<small>kPa</small>");
pressure.onchange = () =>
  set(
    "pressure",
    Math.max(80, Math.min(105, +pressure.value || state.pressure / 1000)) *
      1000,
  );
pressure.onkeydown = (e) => {
  if (e.key === "Enter") pressure.blur();
};
function preset(i) {
  const s = sites[i];
  Object.assign(state, {
    rpm: 3000,
    temp: s.temp,
    pressure: s.pressure,
    trim: 0,
  });
  $("preset").value = i;
  render();
}
$("preset").onchange = () => preset(+$("preset").value);
$("reset").onclick = () => {
  for (const id of ["solo", "cut", "play", "flow"])
    if ($(id).classList.contains("active") !== ["play", "flow"].includes(id))
      $(id).click();
  tab = stage = station = blade = 0;
  $("plot").selectedIndex = 0;
  preset(1);
  viewer.focus();
};
$("help").onclick = () => $("notes").showModal();
$("explain").innerHTML =
  `<h3>Operating conditions</h3><p>Four project cases and 215 points on compressor speed lines are embedded here. RPM and inlet temperature alone leave the flow undetermined. Flow trim moves from the low-flow end (−100%) through the reference position (0%) to the high-flow end (+100%) of the sampled line. It is a position on the map, not a percent change in mass flow.</p>
<p>At 3,000 rpm and zero trim each preset uses its saved stage results. Other settings interpolate between adjacent speed, flow and temperature samples, using the same normalized flow position at each speed. Inlet pressure scales mass flow, density, Reynolds number and pressures proportionally. Humidity follows the inlet cases. The project used fixed operating clearances for each speed sweep.</p>
<p>These steady mean-line estimates support design exploration. Sample boundaries are not certified surge or choke limits. Blade dimensions and cold gaps are fixed CAD values. Annulus area is geometric. Effective area is inferred from continuity.</p>
<p>Blue rotors and copper stators use the 30 STEP blade shapes. The hub and shaft are schematic. The inlet guide vane is included in the calculations before R1. Particles illustrate the air path. Shaft motion is 1,000× slower than actual. Pause freezes motion while keeping the calculated operating point.</p>`;
Array.from($("tabs").children).forEach(
  (b, i) =>
    (b.onclick = () => {
      tab = i;
      inspect();
    }),
);
const row = (label, value) =>
  '<div class="row"><span>' + label + "</span><b>" + value + "</b></div>";
const group = (title) => '<div class="tag group">' + title + "</div>";
function inspect() {
  $("stage").textContent = "Stage " + String(stage + 1).padStart(2, "0");
  Array.from($("tabs").children).forEach((b, i) =>
    b.classList.toggle("active", i === tab),
  );
  const pair = result.rows.slice(stage * 2, stage * 2 + 2);
  const names =
    tab === 1 ? ["Rotor", "Stator"] : ["Inlet", "After rotor", "Exit"];
  $("where").replaceChildren();
  names.forEach((n, i) => {
    const b = document.createElement("button");
    b.textContent = n;
    b.classList.toggle("active", i === (tab === 1 ? blade : station));
    b.onclick = () => {
      if (tab === 1) blade = i;
      else station = i;
      inspect();
    };
    $("where").append(b);
  });
  const r = pair[tab === 1 ? blade : station === 2 ? 1 : 0],
    k = station ? 2 : 1;
  const value = (key) => r[key + k];
  const metric = (label, v, unit = "", d = 2) =>
    row(label, f(v, d) + " " + unit);
  let html = "";
  if (tab === 0) {
    html =
      group("Thermodynamics") +
      metric("Total temperature", value("Tt") - 273.15, "°C") +
      metric("Static temperature", value("T") - 273.15, "°C") +
      metric("Total pressure", value("pt") / 1e5, "bar", 3) +
      metric("Static pressure", value("p") / 1e5, "bar", 3) +
      metric("Density", value("rho"), "kg/m³", 3) +
      metric("Stage pressure ratio", pair[1].pt2 / pair[0].pt1, "", 3);
    html +=
      group("Velocity") +
      metric("Axial", value("cx"), "m/s") +
      metric("Tangential", value("ct"), "m/s") +
      metric("Absolute", value("C"), "m/s") +
      metric(
        "Rotor-relative",
        Math.hypot(value("cx"), value("ct") - pair[0].U),
        "m/s",
      ) +
      metric(
        "Absolute flow angle",
        (Math.atan2(value("ct"), value("cx")) * 180) / Math.PI,
        "°",
      ) +
      metric("Rotor inlet tip Mach", pair[0].Mtip, "", 3);
  } else if (tab === 1) {
    const ref = sites.find(
      (s) =>
        s.temp === state.temp &&
        Math.abs(s.pressure - state.pressure) < 0.01 &&
        state.rpm === 3000 &&
        state.trim === 0,
    );
    const [material, temp, gap] = (ref || sites[1]).thermal[2 * stage + blade];
    html =
      group("Row geometry") +
      row("Material", material) +
      row("Blade count", r.count) +
      metric("Chord", r.chord_mm, "mm") +
      metric("Axial chord", r.axial_chord_mm, "mm") +
      metric("Stagger", r.stagger_deg, "°") +
      row(
        "Metal angles",
        f(r.metal_in_deg) + "° / " + f(r.metal_out_deg) + "°",
      ) +
      metric("Solidity", r.sigma, "", 3) +
      metric("Cold clearance", r.cold_mm, "mm");
    html += ref
      ? metric("Blade temperature", temp, "°C") +
        metric("Running gap", gap, "mm", 3)
      : row("Thermal & gap results", "Presets only");
    html +=
      group("Aerodynamics") +
      metric("Blade speed", r.U, "m/s") +
      metric("Incidence", r.inc, "°") +
      metric("Deviation", r.dev, "°") +
      metric("Inlet Mach · row frame", r.M1, "", 3) +
      metric("Diffusion factor", r.DF, "", 3) +
      metric("De Haller ratio", r.DH, "", 3) +
      metric("Loss coefficient", r.omega, "", 4) +
      metric("Reynolds number", r.Re, "", 0);
  } else {
    const suffix = station ? "out" : "in",
      tip = r["tip_" + suffix],
      hub = r["hub_" + suffix];
    const area = (Math.PI * (tip ** 2 - hub ** 2)) / 1e6;
    html =
      group("Annulus") +
      metric("Axial position", r["x_" + suffix], "mm") +
      metric("Tip radius", tip, "mm") +
      metric("Hub radius", hub, "mm") +
      metric("Blade span", tip - hub, "mm") +
      metric("Geometric area", area, "m²", 4) +
      metric(
        "Effective area",
        result.mass / value("rho") / value("cx"),
        "m²",
        4,
      ) +
      group("Throughflow") +
      metric("Mass flow", result.mass, "kg/s", 3) +
      metric("Volume flow", result.mass / value("rho"), "m³/s") +
      metric("Axial speed", value("cx"), "m/s") +
      metric("Density", value("rho"), "kg/m³", 3);
  }
  $("metrics").innerHTML = html;
  plot();
}
function plot() {
  const el = $("chart"),
    ctx = el.getContext("2d"),
    w = (el.width = el.clientWidth * 2),
    h = (el.height = 212);
  const i = $("plot").selectedIndex;
  const values = Array.from(
    { length: 15 },
    (_, n) =>
      [
        result.rows[2 * n + 1].pt2 / 1e5,
        result.rows[2 * n + 1].Tt2 - 273.15,
        result.rows[n * 2].Mtip,
      ][i],
  );
  const unit = [" bar", " °C", " Mach"][i];
  const step = w / 15;
  values.forEach((v, j) => {
    ctx.fillStyle = j === stage ? "#ffb374" : "#549cbb";
    const y = (v / Math.max(...values)) * 160;
    ctx.fillRect(step * j + 4, 174 - y, step - 8, y);
    ctx.fillStyle = "#abc1d6";
    ctx.font = "20px Segoe UI";
    ctx.textAlign = "center";
    ctx.fillText(j + 1, step * (j + 0.5), 204);
  });
  $("bounds").textContent =
    "Stage " + (stage + 1) + "   ·   " + f(values[stage], 3) + unit;
}
$("plot").onchange = plot;
$("chart").onclick = (e) =>
  choose(Math.min(14, Math.floor((e.offsetX / $("chart").clientWidth) * 15)));
function render() {
  result = solve(state);
  const isRef =
    state.rpm === 3000 &&
    state.trim === 0 &&
    sites.some(
      (s) =>
        s.temp === state.temp && Math.abs(s.pressure - state.pressure) < 0.01,
    );
  $("status").textContent = isRef ? "● Reference" : "● Estimate";
  $("status").classList.toggle("est", !isRef);
  pressure.value = (state.pressure / 1000).toFixed(3);
  for (const box of $("controls").children) box.sync();
  const end = result.rows.at(-1);
  $("stats").innerHTML = [
    ["Pressure ratio", f(result.ratio), ": 1"],
    ["Air flow", f(result.mass, 2), "kg/s"],
    ["Outlet temp.", f(end.Tt2 - 273.15, 1), "°C"],
    ["Outlet pressure", f(end.pt2 / 1e5), "bar"],
    ["Isentropic eff.", f(result.eff * 100, 1), "%"],
  ]
    .map(
      ([k, v, u]) =>
        '<div><div class="tag">' +
        k +
        "</div><strong>" +
        v +
        "</strong> <small>" +
        u +
        "</small></div>",
    )
    .join("");
  $("slow").textContent = "1,000× slower · " + f(state.rpm / 1000, 2) + " rpm";
  Array.from($("stages").children).forEach((b, i) =>
    b.classList.toggle("active", stage === i),
  );
  inspect();
  viewer.update(stage, result, state.rpm);
}
preset(1);
