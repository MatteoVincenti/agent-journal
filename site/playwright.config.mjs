import { defineConfig, devices } from "@playwright/test";

const address = "http://127.0.0.1:4173/agent-journal/";
const chrome = { channel: "chrome" };

export default defineConfig({
  testDir: "tests",
  outputDir: ".playwright-results",
  fullyParallel: true,
  forbidOnly: true,
  reporter: "list",
  use: { baseURL: address, trace: "retain-on-failure" },
  projects: [
    { name: "desktop", use: { ...devices["Desktop Chrome"], ...chrome } },
    { name: "mobile", use: { ...devices["Pixel 7"], ...chrome } },
    // Only Chrome can start with a larger default text size.
    { name: "iphone", use: devices["iPhone 15"], testIgnore: "large-text.spec.js" },
  ],
  webServer: { command: "python3 -B serve.py 4173", url: address },
});
