import { defineConfig } from "vite";
import react from "@vitejs/plugin-react";

export default defineConfig({
  plugins: [react()],
  css: { postcss: {} },
    server: { proxy: Object.fromEntries(["/predict", "/history", "/report"].map((p) => [p, "http://127.0.0.1:8000"])) },
});