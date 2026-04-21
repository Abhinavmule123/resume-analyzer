import { defineConfig } from "vite";
import react from "@vitejs/plugin-react";

export default defineConfig({
  plugins: [react()],
  server: {
    host: true,
    // Dedicated port so this app does not fight another Vite project on 5173.
    // If 5175 is taken, Vite picks the next free port — read the terminal for the URL.
    port: 5175,
    strictPort: false,
    proxy: {
      "/api": {
        // Try both; Windows sometimes resolves localhost vs 127.0.0.1 differently
        target: "http://127.0.0.1:8000",
        changeOrigin: true,
        rewrite: (path) => path.replace(/^\/api/, ""),
        configure: (proxy) => {
          proxy.on("error", (err) => {
            console.error("[vite proxy /api]", err.message);
          });
        },
      },
    },
  },
});
