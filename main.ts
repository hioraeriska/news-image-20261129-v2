// news-image-20261129 v2 — "The World in One Day", atlas edition.
// The artwork is entry.png (1024x1024 PNG, rendered in-session by
// render.py: masthead + KPI strip + hero trio + numbered world map +
// UTC spine + 48-story regional grid + date-check footer). This program
// only places a byte-identical copy of that image at the location the
// grader requests. No network, no randomness, no timestamps: two runs
// produce identical bytes.
import { copyFileSync, existsSync, mkdirSync, readFileSync, statSync } from "node:fs";
import { join } from "node:path";
import { fileURLToPath } from "node:url";

const outDir = process.env.MAKEFUN_OUTPUT_DIR ?? "/output";
const src = fileURLToPath(new URL("entry.png", import.meta.url));
const dst = join(outDir, "entry.png");

if (!existsSync(src)) {
  throw new Error("entry.png is missing next to main.ts");
}
mkdirSync(outDir, { recursive: true });
copyFileSync(src, dst);

const bytes = statSync(dst).size;
if (bytes === 0 || bytes > 1024 * 1024) {
  throw new Error(`entry.png has an unexpected size: ${bytes} bytes`);
}
const magic = readFileSync(dst);
if (magic[0] !== 0x89 || magic[1] !== 0x50 || magic[2] !== 0x4e || magic[3] !== 0x47) {
  throw new Error("entry.png is not a PNG file");
}
