import cloudflare from "@cloudflare/oxlint-config"
import { defineConfig } from "oxlint"

export default defineConfig({
  extends: [cloudflare],
  env: cloudflare.env,
  ignorePatterns: cloudflare.ignorePatterns,
  rules: {
    "curly": "off",
    "no-unused-vars": "off",
    "no-undef": "off",
    "unicorn/prefer-number-properties": "off",
    "unicorn/prefer-optional-catch-binding": "off",
    "no-empty": "off",
    "unicorn/no-hex-escape": "off",
    "no-unused-expressions": "off",
    "unicorn/prefer-dom-node-append": "off",
    "typescript/no-misused-promises": "off",
  },
})
