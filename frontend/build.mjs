import fs from "node:fs";
import path from "node:path";

const backendUrl = (
  process.env.BACKEND_URL ||
  process.env.VITE_BACKEND_URL ||
  process.env.NEXT_PUBLIC_BACKEND_URL ||
  ""
)
  .trim()
  .replace(/\/+$/, "");

if (backendUrl) {
  const configPath = path.resolve("js", "config.js");
  const content = `// Generated at build time from BACKEND_URL\nwindow.TR_BACKEND_URL = ${JSON.stringify(backendUrl)};\n`;
  fs.writeFileSync(configPath, content, "utf8");
  console.log(`Configured js/config.js with BACKEND_URL=${backendUrl}`);
} else {
  console.log("BACKEND_URL not set; keeping existing js/config.js");
}
