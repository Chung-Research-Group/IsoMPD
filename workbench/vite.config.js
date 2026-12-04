import fs from "node:fs";
import path from "node:path";
import { defineConfig } from "vite";
import react from "@vitejs/plugin-react";
import { viteSingleFile } from "vite-plugin-singlefile";
import { PLACEHOLDER, modelsDir, pythonConfig } from "./scripts/python-config.mjs";

// `isompd app` writes the configuration into the built page and serves the model files.
// The development server does the same: it reads the package source each time that the page loads.
const devServer = () => ({
  name: "isompd-dev",
  apply: "serve",
  transformIndexHtml: (html) => html.replace(PLACEHOLDER, JSON.stringify(pythonConfig()).replace(/</g, "\\u003c")),
  configureServer(server) {
    server.middlewares.use((req, res, next) => {
      const m = /^\/models\/(full|article)\/((?:kx|kx_extended|widom_only)_(?:CO2|CH4|N2)\.npz)$/.exec((req.url || "").split("?")[0]);
      if (!m) return next();
      const file = path.join(modelsDir, m[1], m[2]);
      if (!fs.existsSync(file)) return next();
      res.setHeader("Content-Type", "application/octet-stream");
      fs.createReadStream(file).pipe(res);
    });
  },
});

export default defineConfig({
  base: "./",
  plugins: [react(), viteSingleFile(), devServer()],
  build: { target: "es2020", chunkSizeWarningLimit: 2000 },
  server: { fs: { allow: [".."] } }, // the logo comes from ../docs/assets
});
