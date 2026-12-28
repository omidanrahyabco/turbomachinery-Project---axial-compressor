# Axial Compressor Lab

[Download the standalone Windows browser app](https://github.com/omidanrahyabco/turbomachinery-Project---axial-compressor/raw/refs/heads/claude/pensive-archimedes-a5rhlh/Axial%20Compressor%20Lab/build/Axial%20Compressor%20Lab.html)

Save the HTML file, then open it in Chrome or Edge with WebGL 2 enabled. The file contains the 3D geometry, controls and operating data. You can share it on its own and use it offline.

## Explore the compressor

Drag to orbit, right-drag to pan and scroll to zoom. Select a blade or a stage number. Use **Isolate stage** for a closer look, then switch between **Air state**, **Blades** and **Passage**.

Choose a reference condition or adjust shaft speed, inlet temperature, pressure and flow trim. The app uses 215 operating points across four inlet conditions. It interpolates between sampled conditions and scales pressures and mass flow with inlet pressure. Flow trim selects a position on the sampled speed line. The range endpoints represent data limits. Blade temperatures and running gaps are available at the four reference conditions. See **Model notes** for assumptions.

## Build the HTML

From [source](source/), use a current Node.js LTS installation and run the following commands.

```sh
npm ci
npm run build
```

The output is [build/Axial Compressor Lab.html](build/Axial%20Compressor%20Lab.html). The source directory contains both prepared datasets, so the build works independently of the rest of the repository.

- [app.js](source/app.js) and [shell.html](source/shell.html) define the controls, inspector and layout.
- [viewer.js](source/viewer.js) renders the 30 rows using Three.js and [blades.json](source/blades.json).
- [model.js](source/model.js) evaluates operating conditions from [points.json](source/points.json).

## Refresh the engineering inputs

These optional steps require the full repository.

- To rebuild the operating table, install Python 3.10 or newer, NumPy and Cantera 3.2.0. Run `python generate_points.py` in [source](source/). It calls the [compressor model](../Final-Organized-1/Final-4/meanline/) and checks the pressure ratios against the saved speed lines.
- To refresh the CAD meshes, run `npm ci` and `node mesh.js` in the [video source directory](../phase%203%20video/source/). Copy its generated `blades.json` into this app’s source directory.

Run `npm run build` in the app source directory after changing either dataset.
