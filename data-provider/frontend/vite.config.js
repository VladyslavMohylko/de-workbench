import react from "@vitejs/plugin-react";
import { defineConfig } from "vite";

export default defineConfig({
  plugins: [react()],
  // Only for "npm run dev": send API calls to the running data provider.
  server: { proxy: { "/api": "http://localhost:8000" } },
});
