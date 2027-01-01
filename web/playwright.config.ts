import { defineConfig } from "@playwright/test"

const baseURL = "http://127.0.0.1:18923"

export default defineConfig({
  testDir: "./e2e",
  workers: 1,
  use: { baseURL, viewport: { width: 1280, height: 800 } },
  webServer: {
    command: "python e2e/serve.py",
    url: baseURL + "/api/health",
    reuseExistingServer: false,
  },
})
