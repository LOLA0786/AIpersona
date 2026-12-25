import { defineConfig } from "vite";
import react from "@vitejs/plugin-react";

const proxy = {
  "/v2": "http://127.0.0.1:8000",
  "/docs": "http://127.0.0.1:8000",
  "/openapi.json": "http://127.0.0.1:8000",
};
export default defineConfig({
  plugins: [react()],
  server: { port: 5173, proxy },
  preview: { proxy },
});
