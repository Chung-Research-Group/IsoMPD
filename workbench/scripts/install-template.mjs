// Copy the built one-file page into the Python package, where `isompd app` reads it.
import fs from "node:fs";
import path from "node:path";
import { fileURLToPath } from "node:url";
import { PLACEHOLDER, packageDir } from "./python-config.mjs";

const here = path.dirname(fileURLToPath(import.meta.url));
const page = fs.readFileSync(path.resolve(here, "../dist/index.html"), "utf8");
const count = page.split(PLACEHOLDER).length - 1;
if (count !== 1) throw new Error(`The built page must contain ${PLACEHOLDER} one time, found ${count}`);
if (/<(script|link)[^>]+(src|href)="\.?\/?assets\//.test(page)) throw new Error("The built page still loads separate asset files");
const target = path.join(packageDir, "app", "isompd_app.html");
fs.mkdirSync(path.dirname(target), { recursive: true });
fs.writeFileSync(target, page);
console.log(`wrote ${path.relative(process.cwd(), target)} (${(page.length / 1024).toFixed(0)} kB)`);
