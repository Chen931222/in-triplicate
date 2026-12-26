// What the PDF reader needs beside its code: Chinese character maps, stand-in fonts, and the decoders for pictures as office scanners pack them.
import { cpSync, rmSync } from 'node:fs';
rmSync('static/pdfjs', { recursive: true, force: true });
for (const d of ['cmaps', 'standard_fonts']) cpSync(`node_modules/pdfjs-dist/${d}`, `static/pdfjs/${d}`, { recursive: true });
cpSync('node_modules/pdfjs-dist/wasm', 'static/pdfjs/wasm', { recursive: true, filter: (f) => !/quickjs/i.test(f) });
