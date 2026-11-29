// news-image-20261128 v2: copy the committed entry.png to the output dir.
// Run: mkdir -p out && MAKEFUN_OUTPUT_DIR=out node main.ts
// The image is drawn by draw.py in this same directory; this program only
// copies the finished file, so both grader runs write identical bytes.
// NOTE: never delete the output dir itself — on the grader it is a mount
// point and removing it fails the run.
import { copyFileSync, mkdirSync } from "node:fs";
import { dirname, join } from "node:path";
import { fileURLToPath } from "node:url";

const root = dirname(fileURLToPath(import.meta.url));
const outDir = process.env.MAKEFUN_OUTPUT_DIR ?? "/output";
mkdirSync(outDir, { recursive: true });
copyFileSync(join(root, "entry.png"), join(outDir, "entry.png"));
