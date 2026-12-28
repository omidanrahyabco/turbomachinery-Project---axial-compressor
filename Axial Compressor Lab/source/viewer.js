import * as T from "three";
import { OrbitControls } from "three/addons/controls/OrbitControls.js";
import meshes from "./blades.json";
import { geometry } from "./points.json";
const tau = 2 * Math.PI;
export function createViewer(container, select) {
  const renderer = new T.WebGLRenderer({ alpha: true, antialias: true });
  renderer.setPixelRatio(Math.min(devicePixelRatio, 1.5));
  const canvas = renderer.domElement;
  container.prepend(canvas);
  const scene = new T.Scene(),
    camera = new T.OrthographicCamera(-2, 2, 2, -2, 0.01, 100);
  const controls = new OrbitControls(camera, canvas);
  controls.minZoom = 0.35;
  controls.maxZoom = 24;
  controls.zoomToCursor = true;
  const light = (x, y, z, color, strength) => {
    const beam = new T.DirectionalLight(color, strength);
    beam.position.set(x, y, z);
    scene.add(beam);
  };
  scene.add(new T.HemisphereLight(0xdbeaff, 0x8c9baa, 1.4));
  light(-4, 6, 4, 0xffffff, 2.5);
  light(2, 2, -4, 0xa1dfff, 3);
  light(1, -4, 2, 0x9fc5ff, 1.25);

  const frontPlane = new T.Plane(new T.Vector3(0, 0, -1), 0);
  renderer.clippingPlanes = [];
  const material = (color) =>
    new T.MeshStandardMaterial({
      color,
      side: T.DoubleSide,
      roughness: 0.39,
      metalness: 0.32,
    });
  const rings = meshes.map((m, i) => {
    const g = new T.BufferGeometry();
    g.setAttribute("position", new T.Float32BufferAttribute(m.v, 3));
    g.setAttribute("normal", new T.Float32BufferAttribute(m.n, 3));
    g.setIndex(m.f);
    g.scale(0.001, 0.001, 0.001);
    g.translate(-1.6, 0, 0);
    const count = geometry[i].count;
    const mesh = new T.InstancedMesh(g, material(0xffffff), count);
    mesh.userData.index = i;
    for (let j = 0; j < count; j++)
      mesh.setMatrixAt(j, new T.Matrix4().makeRotationX((tau * j) / count));
    scene.add(mesh);
    return mesh;
  });
  const profile = geometry.flatMap((r) =>
    ["in", "out"].map(
      (k) =>
        new T.Vector2(r["hub_" + k] / 1000 - 0.003, r["x_" + k] / 1000 - 1.6),
    ),
  );
  profile.unshift(new T.Vector2(0, -1.65), new T.Vector2(0.755, -1.65));
  profile.push(new T.Vector2(1.04, 1.65), new T.Vector2(0, 1.65));
  const hub = new T.Mesh(new T.LatheGeometry(profile, 96), material(0x52687e));
  hub.rotation.z = -Math.PI / 2;
  scene.add(hub);
  const shaft = new T.Mesh(
    new T.CylinderGeometry(0.31, 0.31, 3.94, 80),
    material(0x8ba2b8),
  );
  shaft.rotation.z = Math.PI / 2;
  scene.add(shaft);
  const cloud = new T.BufferGeometry(),
    count = 1400;
  const seed = (i) => {
    const x = Math.sin(i * 33.555 + 12.567) * 43758.55;
    return x - Math.floor(x);
  };
  const seeds = Array.from({ length: count }, (_, j) => [
    seed(j),
    seed(j + count),
    seed(j + 2 * count),
  ]);
  const xyz = new T.Float32BufferAttribute(new Float32Array(count * 3), 3),
    colors = xyz.clone();
  cloud.setAttribute("position", xyz);
  cloud.setAttribute("color", colors);
  const air = new T.Points(
    cloud,
    new T.PointsMaterial({
      size: 2.7,
      vertexColors: true,
      transparent: true,
      opacity: 0.9,
      depthWrite: false,
      blending: T.AdditiveBlending,
    }),
  );
  air.frustumCulled = false;
  scene.add(air);
  let stage = 0,
    isolated = false,
    cut = false,
    running = true,
    angle = 0,
    elapsed = 0,
    rpm = 3000,
    rows = [],
    dirty = true;
  function focus(view = "home") {
    const target = isolated
      ? (geometry[2 * stage].x_in + geometry[2 * stage + 1].x_out) / 2000 - 1.6
      : 0;
    controls.target.set(target, 0, 0);
    camera.position
      .set(
        ...{ home: [-4.6, 2.55, 8], front: [-9, 0, 0], side: [0, 0, 9] }[view],
      )
      .add(controls.target);
    camera.zoom = isolated ? 1.07 : 1;
    camera.updateProjectionMatrix();
    controls.update();
    dirty = true;
  }
  function resize() {
    const w = container.clientWidth,
      h = container.clientHeight;
    renderer.setSize(w, h, false);
    const height = Math.max(isolated ? 3.95 : 4.18, (5.25 * h) / w);
    camera.top = height / 2;
    camera.bottom = -height / 2;
    camera.left = (-height * w) / h / 2;
    camera.right = -camera.left;
    camera.updateProjectionMatrix();
    dirty = true;
  }
  new ResizeObserver(resize).observe(container);
  controls.addEventListener("change", () => (dirty = true));
  function update(index, state, speed) {
    const changed = index !== stage;
    stage = index;
    rows = state.rows;
    rpm = speed;
    rings.forEach((mesh, i) => {
      const active = Math.floor(i / 2) === stage;
      mesh.visible = !isolated || active;
      mesh.material.color.set(
        active ? (i % 2 ? 0xff983b : 0x29c5ff) : i % 2 ? 0xb68e6e : 0x7699b7,
      );
      mesh.material.emissive.set(
        active ? (i % 2 ? 0x472004 : 0x003451) : 0x05090c,
      );
    });
    hub.visible = shaft.visible = !isolated;
    if (isolated && changed) focus();
    dirty = true;
  }
  const ray = new T.Raycaster();
  let down;
  canvas.addEventListener(
    "pointerdown",
    (e) => (down = [e.clientX, e.clientY]),
  );
  canvas.addEventListener("click", (e) => {
    if (!down || Math.hypot(e.clientX - down[0], e.clientY - down[1]) > 5)
      return;
    const rect = canvas.getBoundingClientRect();
    ray.setFromCamera(
      {
        x: (2 * e.offsetX) / rect.width - 1,
        y: 1 - (2 * e.offsetY) / rect.height,
      },
      camera,
    );
    const hits = ray.intersectObjects(
      rings.filter((m) => m.visible),
      false,
    );
    const hit = hits.find((h) => !cut || h.point.z <= 0);
    if (hit) select(Math.floor(hit.object.userData.index / 2));
  });
  function particles() {
    const lo = isolated ? rows[stage * 2].x_in / 1000 - 0.09 : -1.25;
    const hi = isolated ? rows[stage * 2 + 1].x_out / 1000 + 0.09 : 4.45;
    const span = hi - lo;
    const visibleCount = isolated
      ? Math.max(45, Math.floor((count * span) / 5.7))
      : count;
    cloud.setDrawRange(0, visibleCount);
    for (let j = 0; j < visibleCount; j++) {
      const x =
        lo +
        ((seeds[j][0] * span +
          elapsed * rows[0].cx1 * (0.95 + (0.1 * (j % 13)) / 12)) %
          span);
      let k = 0;
      while (k < 29 && rows[k].x_out < x * 1000) k++;
      const r = rows[k],
        f = T.MathUtils.clamp((x * 1000 - r.x_in) / (r.x_out - r.x_in), 0, 1);
      const tip = T.MathUtils.lerp(r.tip_in, r.tip_out, f) / 1000,
        base = T.MathUtils.lerp(r.hub_in, r.hub_out, f) / 1000;
      const radius = base + (tip - base) * (0.04 + 0.92 * seeds[j][1]);
      const t = seeds[j][2] * tau + x * 0.57;
      xyz.setXYZ(j, x - 1.6, radius * Math.cos(t), radius * Math.sin(t));
      const heat = k / 29;
      colors.setXYZ(j, 0.07 + 0.93 * heat, 0.7 - 0.38 * heat, 1 - 0.94 * heat);
    }
    xyz.needsUpdate = colors.needsUpdate = true;
  }
  let last = performance.now();
  function draw(now) {
    const dt = (now - last) / 1000;
    last = now;
    if (rows.length && (dirty || running)) {
      if (running) {
        elapsed += dt / 1000;
        angle += (dt * rpm * tau) / 60000;
      }
      for (let i = 0; i < 30; i += 2) rings[i].rotation.x = angle;
      if (air.visible) particles();
      renderer.render(scene, camera);
      dirty = false;
    }
    requestAnimationFrame(draw);
  }
  resize();
  focus();
  requestAnimationFrame(draw);
  return {
    update,
    focus,
    toggle(key) {
      dirty = true;
      if (key === "play") return (running = !running);
      if (key === "flow") return (air.visible = !air.visible);
      if (key === "cut") {
        cut = !cut;
        renderer.clippingPlanes = cut ? [frontPlane] : [];
        return cut;
      }
      isolated = !isolated;
      update(stage, { rows }, rpm);
      resize();
      focus();
      return isolated;
    },
  };
}
