# Automated Resume Analyzer for Job Portals

**Deploy & share a public link:** see **[DEPLOYMENT.md](./DEPLOYMENT.md)** (Vercel + Render + optional MongoDB Atlas).

Production-style web app: upload **PDF/DOCX** resumes, extract structured fields with **spaCy** and a skill lexicon, store results in **MongoDB**, and score matches against a job description using **sentence-transformers** (MiniLM), **TF–IDF cosine similarity**, and **skill coverage**. Includes keyword density, missing-skill highlights, narrative recommendations, and **PDF report** download.

## Architecture

| Layer | Stack |
|--------|--------|
| Frontend | React 18, Vite 6, Tailwind CSS 3, Axios, Recharts |
| Backend | FastAPI, Motor (async MongoDB) |
| NLP | spaCy `en_core_web_sm`, scikit-learn, sentence-transformers |
| Documents | PyMuPDF, python-docx, ReportLab (PDF reports) |

## Repository layout

```
backend/app/          # FastAPI app (main, parser, nlp, matcher, database, routes)
backend/requirements.txt
backend/sample_data/  # Example resume + job description text
frontend/             # React UI
docker/               # Dockerfile + docker-compose (API + MongoDB)
```

## Prerequisites

- **Python 3.11+** (tested on 3.11–3.13; use **3.11** in Docker)
- **Node.js 20+** (for the frontend)
- **MongoDB** (optional). If Mongo is not running, the API **automatically uses in-memory storage** so upload and analyze still work (history resets when you stop the server).

### Quick start (Windows)

Double-click **`start-dev.bat`** in the project root (after `backend` venv + `pip install` + spaCy model). It uses `START /D` so paths **with spaces** (e.g. `Resume Analyzer`) work. It opens two windows: API on **http://127.0.0.1:8000** and the UI (default **http://127.0.0.1:5175**). If that port is busy, Vite prints the real URL in the UI window — use that link. Use **127.0.0.1** in the browser. You can run **`npm start` from the repo root** or **`cd frontend` then `npm start`**. Alternatives: **`backend/run-server.bat`** and **`frontend/run-ui.bat`** in separate terminals.

---

## Backend (local)

```bash
cd backend
python -m venv .venv
# Windows: .venv\Scripts\activate
# macOS/Linux: source .venv/bin/activate

pip install -r requirements.txt
python -m spacy download en_core_web_sm
```

Set environment (or copy root `.env.example` to `.env` and load it):

| Variable | Default | Description |
|----------|---------|-------------|
| `MONGODB_URL` | `mongodb://localhost:27017` | MongoDB connection string |
| `MONGODB_DB_NAME` | `resume_analyzer` | Database name |
| `CORS_ORIGINS` | `http://localhost:5173,...` | Comma-separated allowed browser origins |

Start MongoDB (example with Docker):

```bash
docker run -d --name resume-mongo -p 27017:27017 mongo:7
```

Run the API from the **`backend`** directory so the `app` package resolves:

```bash
cd backend
uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```

- Health: `GET http://localhost:8000/health`
- **POST** `/upload` — multipart `file` (PDF/DOCX)
- **POST** `/analyze` — JSON `{ "resume_id", "job_description", "use_semantic": true }`
- **GET** `/history` — recent analyses
- **GET** `/resume/{id}` — one document (truncated raw text)
- **GET** `/report/{id}` — PDF report

---

## Frontend (local)

```bash
cd frontend
npm install
npm start
```

Opens the Vite dev server (default port **5175** — **http://localhost:5175**). With **no** `VITE_API_URL`, requests go to **`/api/...`** and `vite.config.js` proxies to `http://127.0.0.1:8000` (start the backend first).

Production build:

```bash
cd frontend
npm run build
npm run preview   # optional: test static build
```

### Troubleshooting: `Not Found` (404) on upload or analyze

1. **`VITE_API_URL` must be the API origin only** — e.g. `http://127.0.0.1:8000`, **not** `http://127.0.0.1:8000/api`. The app calls `/upload` and `/analyze` on that host. A trailing `/api` in the env var caused double paths and **404** responses.
2. **Local dev:** leave `VITE_API_URL` **unset** so the UI uses `/api/...` and Vite proxies to port **8000**. Start the backend first: `uvicorn app.main:app --port 8000` from `backend/`.
3. **MongoDB** must be running; the API connects on startup. If the server fails to start, fix `MONGODB_URL` or start Mongo (e.g. Docker on port 27017).

---

## Docker Compose (API + MongoDB)

From the **repository root**:

```bash
docker compose -f docker/docker-compose.yml up --build
```

API: `http://localhost:8000`. Point the frontend at this URL via `VITE_API_URL` when building for production (see below).

---

## Environment variables (deployment)

### Backend (Render / Railway / Fly.io)

| Key | Example |
|-----|---------|
| `MONGODB_URL` | `mongodb+srv://user:pass@cluster.mongodb.net` (MongoDB Atlas) |
| `MONGODB_DB_NAME` | `resume_analyzer` |
| `CORS_ORIGINS` | `https://your-app.vercel.app` |

**Start command** (Render/Railway):

```bash
uvicorn app.main:app --host 0.0.0.0 --port ${PORT:-8000}
```

**Build** (if not using Dockerfile): install from `backend/requirements.txt`, then `python -m spacy download en_core_web_sm`. Set **root directory** to `backend` or run commands from `backend` with `PYTHONPATH` including the backend folder.

**Docker**: use `docker/Dockerfile` (build context = repo root; see `docker-compose`).

### Frontend (Vercel / Netlify)

| Key | Value |
|-----|--------|
| `VITE_API_URL` | Public HTTPS URL of your API (no trailing slash), e.g. `https://resume-api.onrender.com` |

**Vercel**

1. Import repo; set **Root Directory** to `frontend`.
2. Build: `npm run build`; Output: `dist`.
3. Add environment variable `VITE_API_URL` in the Vercel project settings.

**Netlify**

- Build: `cd frontend && npm install && npm run build`
- Publish directory: `frontend/dist`
- Same `VITE_API_URL` in Netlify UI.

`frontend/vercel.json` includes SPA rewrites so client-side routes work.

---

## Sample data

- `backend/sample_data/example_resume.txt` — example resume text.
- `backend/sample_data/example_job_description.txt` — example JD.
- The UI includes **Load sample JD** on the dashboard for quick demos.

---

## First run checklist

1. MongoDB reachable at `MONGODB_URL`.
2. spaCy model: `python -m spacy download en_core_web_sm`.
3. First **analyze** request downloads the **sentence-transformers** MiniLM weights (~80MB); allow time and network.

---

## License

MIT (adjust as needed for your organization).
