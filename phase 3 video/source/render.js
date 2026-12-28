const { chromium } = require("playwright-core");
const fs = require("fs"),
  path = require("path");
const { spawn } = require("child_process");
const { once } = require("events");

const preview = process.argv.includes("--preview");
async function main() {
  const browser = await chromium.launch({
    executablePath:
      process.env.CHROME ||
      "C:/Program Files/Google/Chrome/Application/chrome.exe",
    headless: true,
  });
  try {
    const page = await browser.newPage({
      viewport: { width: 1920, height: 1080 },
    });
    page.on("pageerror", (e) => console.error(e));
    await page.route("http://film.local/**", (route) => {
      const file = new URL(route.request().url()).pathname.slice(1);
      if (!/^(index.html|film.js|frames\/[a-z0-9]+\.jpg)$/.test(file))
        return route.abort();
      return route.fulfill({ path: path.resolve(file) });
    });
    await page.goto("http://film.local/index.html");
    await page.evaluate(
      (data) => (window.model = data),
      JSON.parse(fs.readFileSync("model.json")),
    );
    const frames = preview
      ? [
          1, 14, 24, 34, 44, 54, 64, 74, 84, 94, 104, 114, 124, 134, 144, 154,
          164, 174,
        ].map((t) => t * 24)
      : Array.from({ length: 178 * 24 }, (_, i) => i);
    const encoder = preview
      ? null
      : spawn(
          process.env.FFMPEG || "ffmpeg",
          [
            "-y",
            "-loglevel",
            "error",
            "-f",
            "image2pipe",
            "-framerate",
            "24",
            "-vcodec",
            "mjpeg",
            "-i",
            "-",
            "-an",
            "-c:v",
            "libx264",
            "-preset",
            "veryfast",
            "-crf",
            "17",
            "-pix_fmt",
            "yuv420p",
            "-movflags",
            "+faststart",
            "M701JAC_Final.mp4",
          ],
          { stdio: ["pipe", "inherit", "inherit"] },
        );
    for (const frame of frames) {
      const bytes = Buffer.from(
        await page.evaluate(async (frame) => {
          await window.seek(frame / 24);
          return document
            .querySelector("canvas")
            .toDataURL("image/jpeg", 0.95)
            .split(",")[1];
        }, frame),
        "base64",
      );
      if (preview) fs.writeFileSync("test" + frame / 24 + ".jpg", bytes);
      else if (!encoder.stdin.write(bytes)) await once(encoder.stdin, "drain");
      if (frame % 480 === 0) console.log(frame / 24, "seconds rendered");
    }
    if (encoder) {
      encoder.stdin.end();
      const [status] = await once(encoder, "close");
      if (status) throw Error("Encoding failed");
    }
  } finally {
    await browser.close();
  }
}
main().catch((e) => {
  console.error(e);
  process.exit(1);
});
