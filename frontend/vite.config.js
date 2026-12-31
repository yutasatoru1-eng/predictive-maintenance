import react from "@vitejs/plugin-react";
import { defineConfig } from "vite";

const api = "http://127.0.0.1:8000";

export default defineConfig({
  plugins: [react()],
  // Pass these addresses on to the FastAPI backend
  server: { proxy: { "/machines": api, "/readings": api, "/alerts": api, "/predict": api } },
});
