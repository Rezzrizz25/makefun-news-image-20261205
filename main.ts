// The World Today — Saturday 5 December 2026 (make.fun news-image-20261205).
//
// The front page is drawn at build time by gen_image.py (Pillow, fully
// deterministic) and committed here as entry.png. This program's job is to
// prove that image is a whole, valid PNG of the right size and copy it to
// the harness output directory. It makes no network calls, reads no clock,
// and writes the same bytes on every run.

import { copyFileSync, mkdirSync, readFileSync, statSync } from "node:fs";
import { dirname, join } from "node:path";
import { fileURLToPath } from "node:url";
import { inflateSync } from "node:zlib";

const HERE = dirname(fileURLToPath(import.meta.url));
const SOURCE = join(HERE, "entry.png");
const OUT_DIR = process.env.MAKEFUN_OUTPUT_DIR ?? "/output";
const OUT = join(OUT_DIR, "entry.png");

const PNG_MAGIC = Buffer.from([0x89, 0x50, 0x4e, 0x47, 0x0d, 0x0a, 0x1a, 0x0a]);
const MAX_BYTES = 1024 * 1024;
const WANT_W = 1024;
const WANT_H = 1024;

// CRC-32 (IEEE 802.3) table, built once from the polynomial.
const CRC_TABLE = (() => {
  const table = new Uint32Array(256);
  for (let n = 0; n < 256; n++) {
    let c = n;
    for (let k = 0; k < 8; k++) c = c & 1 ? 0xedb88320 ^ (c >>> 1) : c >>> 1;
    table[n] = c >>> 0;
  }
  return table;
})();

function crc32(buf: Buffer): number {
  let c = 0xffffffff;
  for (const b of buf) c = CRC_TABLE[(c ^ b) & 0xff] ^ (c >>> 8);
  return (c ^ 0xffffffff) >>> 0;
}

function fail(msg: string): never {
  throw new Error(`entry.png rejected: ${msg}`);
}

// Read the committed image and check its size before parsing anything.
const bytes = readFileSync(SOURCE);
if (bytes.length > MAX_BYTES) {
  fail(`file is ${bytes.length} bytes, over the 1 MiB limit`);
}
if (bytes.length < 8 || !bytes.subarray(0, 8).equals(PNG_MAGIC)) {
  fail("missing PNG signature");
}

// Walk every chunk: length, type, data, stored CRC. A truncated or
// corrupted file fails here, before the judge ever sees it.
let offset = 8;
let width = 0;
let height = 0;
let idatBytes = 0;
let sawIhdr = false;
let sawIend = false;
const idatParts: Buffer[] = [];

while (offset + 8 <= bytes.length) {
  const len = bytes.readUInt32BE(offset);
  const type = bytes.toString("ascii", offset + 4, offset + 8);
  const dataStart = offset + 8;
  const dataEnd = dataStart + len;
  if (dataEnd + 4 > bytes.length) fail(`chunk ${type} runs past the file end`);
  const data = bytes.subarray(dataStart, dataEnd);
  const storedCrc = bytes.readUInt32BE(dataEnd);
  const actualCrc = crc32(Buffer.concat([Buffer.from(type, "ascii"), data]));
  if (storedCrc !== actualCrc) {
    fail(`chunk ${type} CRC mismatch (stored ${storedCrc}, computed ${actualCrc})`);
  }
  if (type === "IHDR") {
    if (len !== 13) fail("IHDR is not 13 bytes");
    width = data.readUInt32BE(0);
    height = data.readUInt32BE(4);
    sawIhdr = true;
    if (data[8] !== 8) fail(`bit depth ${data[8]}, expected 8`);
    if (data[9] !== 2) fail(`colour type ${data[9]}, expected 2 (truecolour RGB)`);
  } else if (type === "IDAT") {
    idatBytes += len;
    idatParts.push(data);
  } else if (type === "IEND") {
    sawIend = true;
    break;
  }
  offset = dataEnd + 4;
}

if (!sawIhdr) fail("no IHDR chunk");
if (!sawIend) fail("no IEND chunk");
if (width !== WANT_W || height !== WANT_H) {
  fail(`dimensions ${width}x${height}, expected ${WANT_W}x${WANT_H}`);
}
if (idatBytes === 0) fail("no IDAT image data");

// Real non-blank check: inflate the IDAT stream and look at the decoded
// pixels. A compressed-byte count can be fooled by noise; decoded pixels
// cannot. Unfilter every scanline (PNG filters 0-4), then require many
// distinct colours and real per-channel variance — a solid-colour or
// near-empty page fails here.
const idat = Buffer.concat(idatParts);
let raw: Buffer;
try {
  raw = inflateSync(idat);
} catch {
  fail("IDAT stream does not inflate");
}
const BPP = 3; // RGB, 8 bits per channel
const STRIDE = width * BPP;
if (raw.length !== height * (STRIDE + 1)) {
  fail(`inflated data is ${raw.length} bytes, expected ${height * (STRIDE + 1)}`);
}
const pixels = Buffer.alloc(height * STRIDE);
for (let y = 0; y < height; y++) {
  const rowStart = y * (STRIDE + 1);
  const filter = raw[rowStart];
  const row = raw.subarray(rowStart + 1, rowStart + 1 + STRIDE);
  const out = pixels.subarray(y * STRIDE, (y + 1) * STRIDE);
  const prev = y === 0 ? null : pixels.subarray((y - 1) * STRIDE, y * STRIDE);
  for (let x = 0; x < STRIDE; x++) {
    const a = x >= BPP ? out[x - BPP] : 0;
    const b = prev ? prev[x] : 0;
    const c = prev && x >= BPP ? prev[x - BPP] : 0;
    let pred = 0;
    if (filter === 1) pred = a;
    else if (filter === 2) pred = b;
    else if (filter === 3) pred = Math.floor((a + b) / 2);
    else if (filter === 4) {
      const p = a + b - c;
      const pa = Math.abs(p - a);
      const pb = Math.abs(p - b);
      const pc = Math.abs(p - c);
      pred = pa <= pb && pa <= pc ? a : pb <= pc ? b : c;
    } else if (filter !== 0) {
      fail(`unknown scanline filter ${filter} on row ${y}`);
    }
    out[x] = (row[x] + pred) & 0xff;
  }
}
const colours = new Set<number>();
const sums = [0, 0, 0];
const sumsSq = [0, 0, 0];
const n = width * height;
for (let i = 0; i < n; i++) {
  const r = pixels[i * 3];
  const g = pixels[i * 3 + 1];
  const b = pixels[i * 3 + 2];
  colours.add((r << 16) | (g << 8) | b);
  sums[0] += r; sums[1] += g; sums[2] += b;
  sumsSq[0] += r * r; sumsSq[1] += g * g; sumsSq[2] += b * b;
}
if (colours.size < 256) fail(`only ${colours.size} distinct colours — image looks blank`);
const stddevs = sums.map((s, ch) => {
  const mean = s / n;
  return Math.sqrt(Math.max(0, sumsSq[ch] / n - mean * mean));
});
if (stddevs.some((sd) => sd < 8)) {
  fail(`channel stddev too low (${stddevs.map((sd) => sd.toFixed(1)).join(", ")}) — image looks blank`);
}

mkdirSync(OUT_DIR, { recursive: true });
copyFileSync(SOURCE, OUT);
const outSize = statSync(OUT).size;
console.log(
  `entry.png OK: ${width}x${height} PNG, ${bytes.length} bytes, ` +
    `${idatBytes} bytes of IDAT, ${colours.size} distinct colours, ` +
    `channel stddev ${stddevs.map((sd) => sd.toFixed(1)).join("/")} ` +
    `-> ${OUT} (${outSize} bytes)`,
);
