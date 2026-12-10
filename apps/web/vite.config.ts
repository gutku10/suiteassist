import { defineConfig } from "vite";
import react from "@vitejs/plugin-react";
import path from "node:path";

export default defineConfig({
  plugins: [react()],
  resolve: {
    alias: {
      "@suiteassist/api-client": path.resolve(__dirname, "../../packages/api-client/src/index.ts"),
      "@suiteassist/types": path.resolve(__dirname, "../../packages/types/src/index.ts"),
    },
  },
  server: {
    port: 5173,
    host: true,
  },
});
