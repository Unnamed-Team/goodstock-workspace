import { readdirSync, readFileSync, statSync, writeFileSync } from "node:fs";
import { extname, join } from "node:path";
import { brotliCompressSync, constants, gzipSync } from "node:zlib";

const COMPRESSIBLE_EXTENSIONS = new Set([
  ".js",
  ".mjs",
  ".css",
  ".svg",
  ".json",
  ".txt",
  ".html",
  ".xml",
  ".webmanifest",
]);
const MIN_BYTES = 256;

const walk = (dir) =>
  readdirSync(dir).flatMap((name) => {
    const path = join(dir, name);
    return statSync(path).isDirectory() ? walk(path) : [path];
  });

const roots = process.argv.slice(2);
if (roots.length === 0) {
  console.error("usage: node precompress.mjs <dir> [<dir>...]");
  process.exit(1);
}

let files = 0;
let rawBytes = 0;
let brotliBytes = 0;
let gzipBytes = 0;

for (const root of roots) {
  for (const path of walk(root)) {
    if (!COMPRESSIBLE_EXTENSIONS.has(extname(path).toLowerCase())) {
      continue;
    }
    const source = readFileSync(path);
    if (source.length < MIN_BYTES) {
      continue;
    }
    const brotli = brotliCompressSync(source, {
      params: {
        [constants.BROTLI_PARAM_QUALITY]: constants.BROTLI_MAX_QUALITY,
        [constants.BROTLI_PARAM_SIZE_HINT]: source.length,
      },
    });
    const gzip = gzipSync(source, { level: 9 });
    if (brotli.length < source.length) {
      writeFileSync(`${path}.br`, brotli);
    }
    if (gzip.length < source.length) {
      writeFileSync(`${path}.gz`, gzip);
    }
    files += 1;
    rawBytes += source.length;
    brotliBytes += Math.min(brotli.length, source.length);
    gzipBytes += Math.min(gzip.length, source.length);
  }
}

console.log(
  `precompressed files=${files} raw=${rawBytes} gzip=${gzipBytes} brotli=${brotliBytes}`,
);
