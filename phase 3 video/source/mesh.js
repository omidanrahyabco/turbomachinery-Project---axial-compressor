const fs = require("fs");
require("occt-import-js")().then((occt) => {
  const model = occt.ReadStepFile(
    fs.readFileSync("data/Final4_one_per_row.stp"),
    {
      linearDeflectionType: "absolute_value",
      linearDeflection: 0.6,
      angularDeflection: 0.45,
    },
  );
  console.log(model.success, model.meshes.length);
  const blades = model.meshes
    .map((m) => {
      const v = m.attributes.position.array;
      const x = Math.min(...v.filter((_, i) => i % 3 === 0));
      return { x, v, f: m.index.array, n: m.attributes.normal?.array };
    })
    .sort((a, b) => a.x - b.x);
  console.log(blades.map((m) => [m.x.toFixed(), m.f.length / 3, m.n?.length]));
  fs.writeFileSync("blades.json", JSON.stringify(blades));
});
