import { defineConfig } from "vite";
import react from "@vitejs/plugin-react";

export default defineConfig({
  plugins: [react()],

  server: {
    port: 3000,
    // Proxy API calls to FastAPI during development
    proxy: {
      "/api": {
        target:       "http://localhost:8000",
        changeOrigin: true,
        secure:       false,
      },
      "/uploads": {
        target:       "http://localhost:8000",
        changeOrigin: true,
      },
    },
  },

  build: {
    outDir:        "dist",
    sourcemap:     false,
    chunkSizeWarningLimit: 1000,
    rollupOptions: {
      output: {
        manualChunks: {
          vendor:   ["react", "react-dom", "react-router-dom"],
          charts:   ["recharts"],
          motion:   ["framer-motion"],
          icons:    ["lucide-react"],
        },
      },
    },
  },

  preview: { port: 4173 },
});
