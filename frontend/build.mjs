import fs from "node:fs";
import path from "node:path";

let backendUrl = (
  process.env.BACKEND_URL ||
  process.env.VITE_BACKEND_URL ||
  process.env.NEXT_PUBLIC_BACKEND_URL ||
  ""
)
  .trim()
  .replace(/\/+$/, "");

if (backendUrl && !/^https?:\/\//i.test(backendUrl)) {
  const scheme = /^(localhost|127\.0\.0\.1)(:\d+)?$/i.test(backendUrl)
    ? "http://"
    : "https://";
  backendUrl = `${scheme}${backendUrl}`;
}

if (backendUrl) {
  const configPath = path.resolve("js", "config.js");
  const content = `// Generated at build time from BACKEND_URL
window.TR_BACKEND_URL = ${JSON.stringify(backendUrl)};
window.getTrBackendOrigin = function () {
  var raw = (window.TR_BACKEND_URL || "").trim().replace(/\\/+$/, "");
  if (!raw) return "";
  if (/^https?:\\/\\//i.test(raw)) return raw;
  var scheme = /^(localhost|127\\.0\\.0\\.1)(:\\d+)?$/i.test(raw) ? "http://" : "https://";
  return scheme + raw;
};
`;
  fs.writeFileSync(configPath, content, "utf8");
  console.log(`Configured js/config.js with BACKEND_URL=${backendUrl}`);
} else {
  console.log("BACKEND_URL not set; keeping existing js/config.js");
}

// Serve login.html as the root index.html for static hosts (Vercel)
fs.copyFileSync(path.resolve("login.html"), path.resolve("index.html"));
console.log("Copied login.html -> index.html for root route");
