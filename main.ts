// Hand-in for the 6 December 2026 news image.
// draw.py renders the broadsheet; this step delivers the finished PNG.
import { copyFileSync, existsSync, mkdirSync } from "node:fs";
import { dirname, join } from "node:path";
import { fileURLToPath } from "node:url";

const here = dirname(fileURLToPath(import.meta.url));
const source = join(here, "entry.png");
const outDir = process.env.MAKEFUN_OUTPUT_DIR ?? "/output";
const target = join(outDir, "entry.png");

if (!existsSync(source)) {
  throw new Error(`entry.png missing beside main.ts (looked in ${here})`);
}

mkdirSync(outDir, { recursive: true });
copyFileSync(source, target);
const sundayEdition = "38 stories, 12 illustrated, 26 in brief";
console.log(`delivered ${target} (${sundayEdition})`);
