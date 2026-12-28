const fs = require("fs");
fs.mkdirSync("../build", { recursive: true });
const js = require("esbuild").buildSync({
  entryPoints: ["app.js"],
  bundle: true,
  minify: true,
  write: false,
  legalComments: "none",
}).outputFiles[0].text;
const html = fs
  .readFileSync("shell.html", "utf8")
  .replace("/*APP*/", () => js.replace(/<\/script/gi, "<\\/script"));
const license = fs.readFileSync("node_modules/three/LICENSE", "utf8");
fs.writeFileSync(
  "../build/Axial Compressor Lab.html",
  html + "<!-- Three.js\n" + license + "-->",
);
