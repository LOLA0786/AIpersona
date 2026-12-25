// Produce one portable file that also works from disk, without a running API.
import { build } from "vite";
import { mkdir, writeFile } from "node:fs/promises";
const [{ output }] = await build({
  configFile: false,
  publicDir: false,
  define: { "process.env.NODE_ENV": JSON.stringify("production") },
  build: { write: false, lib: { entry: "launch/App.jsx", name: "Launch", formats: ["iife"] } },
});
const js = output.find((item) => item.type === "chunk").code;
const css = output.find((item) => item.fileName.endsWith(".css")).source;
await mkdir("dist", { recursive: true });
await writeFile(
  "dist/launch.html",
  '<!doctype html><html lang="en"><head>' +
    '<meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">' +
    "<meta http-equiv=\"Content-Security-Policy\" content=\"default-src 'none'; style-src 'unsafe-inline'; script-src 'unsafe-inline'; connect-src 'none'; form-action 'none'; base-uri 'none'\">" +
    "<title>AIpersona · Launch pilot</title><style>" + css +
    '</style></head><body><div id="root"></div>' +
    "<script>" + js.replace(/<\/script/gi, "<\\/script") + "</script></body></html>",
);
