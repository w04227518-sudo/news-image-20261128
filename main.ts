// news-image-20261128 entrypoint (Node 22, standard library only).
// The entry image is drawn by draw.py and shipped as entry.png beside
// this file; this program just copies it to the grader's output dir.
//
// Run locally with:
//   mkdir -p out && MAKEFUN_OUTPUT_DIR=out node main.ts

import { copyFileSync, existsSync, mkdirSync, statSync } from "node:fs";
import { join } from "node:path";

const outDir = process.env.MAKEFUN_OUTPUT_DIR ?? "/output";
const src = new URL("./entry.png", import.meta.url);
const dst = join(outDir, "entry.png");

mkdirSync(outDir, { recursive: true });
copyFileSync(src, dst);

const bytes = statSync(dst).size;
if (!existsSync(dst) || bytes > 1048576) {
  console.error(`entry.png problem: ${bytes} bytes (max 1048576)`);
  process.exit(1);
}
console.error(`copied entry.png (${bytes} bytes) to ${dst}`);
