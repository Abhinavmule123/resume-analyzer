import axios from "axios";

/**
 * Backend base URL only — no trailing slash, no `/api` suffix.
 * Examples: "", "http://localhost:8000", "https://api.example.com"
 * Wrong: "http://localhost:8000/api" (we strip `/api` so paths stay /upload not /api/upload)
 */
function normalizeApiBase() {
  const raw = import.meta.env.VITE_API_URL?.trim() || "";
  if (!raw) return "";
  let u = raw.replace(/\/+$/, "");
  if (u.toLowerCase().endsWith("/api")) {
    u = u.slice(0, -4);
  }
  return u.replace(/\/+$/, "");
}

const baseURL = normalizeApiBase();

const client = axios.create({
  baseURL: baseURL || undefined,
  timeout: 120000,
  headers: { "Content-Type": "application/json" },
});

/** Dev: same-origin `/api/...` → Vite proxy strips `/api` and forwards to backend */
function uploadUrl() {
  if (baseURL) return `${baseURL}/upload`;
  return "/api/upload";
}

function analyzeUrl() {
  if (baseURL) return `${baseURL}/analyze`;
  return "/api/analyze";
}

function historyUrl() {
  if (baseURL) return `${baseURL}/history`;
  return "/api/history";
}

function reportUrl(resumeId) {
  if (baseURL) return `${baseURL}/report/${resumeId}`;
  return `/api/report/${resumeId}`;
}

export async function uploadResume(file) {
  const form = new FormData();
  form.append("file", file);
  // Do NOT set Content-Type — browser/axios must add multipart boundary automatically
  const res = await axios.post(uploadUrl(), form, {
    timeout: 120000,
  });
  return res.data;
}

export async function analyzeMatch(resumeId, jobDescription, useSemantic = true) {
  const res = await client.post(analyzeUrl(), {
    resume_id: resumeId,
    job_description: jobDescription,
    use_semantic: useSemantic,
  });
  return res.data;
}

export async function fetchHistory(limit = 30) {
  const res = await client.get(historyUrl(), { params: { limit } });
  return res.data;
}

export function getReportDownloadUrl(resumeId) {
  return reportUrl(resumeId);
}

/** Human-readable message for UI (FastAPI detail string | array | object) */
export function formatApiError(error) {
  const d = error?.response?.data?.detail;
  if (d == null) {
    if (
      error?.code === "ERR_NETWORK" ||
      error?.code === "ECONNREFUSED" ||
      error?.message === "Network Error"
    ) {
      return (
        "Connection failed: backend not reachable at port 8000. " +
        "Open a terminal, cd backend, run: .venv\\Scripts\\python -m uvicorn app.main:app --host 127.0.0.1 --port 8000 " +
        "Then reload this page. Or run start-dev.bat from the project root. " +
        "Remove VITE_API_URL from frontend/.env for local dev (use the /api proxy)."
      );
    }
    return error?.message || "Request failed";
  }
  if (typeof d === "string") return d;
  if (Array.isArray(d)) {
    return d
      .map((x) => (typeof x === "object" && x.msg ? x.msg : JSON.stringify(x)))
      .join("; ");
  }
  if (typeof d === "object") return JSON.stringify(d);
  return String(d);
}
