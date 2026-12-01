// Backend origin for separated deployments (Vercel frontend -> Railway backend).
// Leave empty ("") for local same-origin serving, or set BACKEND_URL in Vercel env vars.
window.TR_BACKEND_URL = window.TR_BACKEND_URL || "";
window.getTrBackendOrigin = function () {
  var raw = (window.TR_BACKEND_URL || "").trim().replace(/\/+$/, "");
  if (!raw) return "";
  if (/^https?:\/\//i.test(raw)) return raw;
  var scheme = /^(localhost|127\.0\.0\.1)(:\d+)?$/i.test(raw) ? "http://" : "https://";
  return scheme + raw;
};
