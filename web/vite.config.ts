import { defineConfig } from "vite"

export default defineConfig({
  build: {
    outDir: "../apps/controller/devlab/static/dist",
    emptyOutDir: false,
    lib: { entry: "src/catalog.tsx", formats: ["es"], fileName: () => "catalog.js" },
  },
  define: { "process.env.NODE_ENV": JSON.stringify("production") },
})
