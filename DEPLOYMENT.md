# Deploy permanently on Render (one platform, free tier)

This project includes a **Render Blueprint** (`render.yaml`) that deploys
**both** the backend API and the React frontend from one repo. You only
need a GitHub account and a Render account. No Vercel. No paid plan.

You will get two public URLs:

| Service | Example URL | Role |
|---------|-------------|------|
| Frontend (static site) | `https://resume-analyzer-ui.onrender.com` | Share this with testers |
| Backend (FastAPI Docker) | `https://resume-analyzer-api.onrender.com` | Called by the frontend |

> Free tier note: Render spins services down after 15 min of inactivity.
> The first request after that takes ~30–60 s to wake the API. Totally fine
> for a demo. Upgrade a service for always-on.

---

## Step 1 — Push the project to GitHub (one time)

From the project root (`d:\Resume Analyzer`) in a terminal:

```bash
git init
git add .
git commit -m "Initial commit: Resume Analyzer"

# Create an EMPTY repo on github.com first (no README, no license),
# then copy the SSH or HTTPS URL it gives you and run:
git branch -M main
git remote add origin https://github.com/<your-username>/resume-analyzer.git
git push -u origin main
```

If you have GitHub CLI (`gh`) installed you can do it in one line instead:

```bash
gh auth login          # only the first time
gh repo create resume-analyzer --public --source=. --remote=origin --push
```

---

## Step 2 — Deploy both services on Render

1. Go to [dashboard.render.com](https://dashboard.render.com).
2. Click **New +** → **Blueprint**.
3. Connect your GitHub account (first time only) and pick the
   `resume-analyzer` repo.
4. Render reads `render.yaml` and shows two services:
   - `resume-analyzer-api` (Docker web service)
   - `resume-analyzer-ui` (Static site)
5. Click **Apply**. Both services start building.

The API build takes ~8–10 minutes the first time (it installs spaCy +
sentence-transformers). The UI build takes ~2 minutes.

---

## Step 3 — Wire the UI to the API (one-time, 30 seconds)

Render assigns each service its own public URL. The UI needs to know the
API URL, which it bakes in at build time.

1. Once the API is live, click it in Render → copy the URL at the top,
   e.g. `https://resume-analyzer-api.onrender.com`.
2. Open the `resume-analyzer-ui` service → **Environment** tab.
3. Edit the `VITE_API_URL` value to that URL. Save.
4. Render auto-rebuilds the UI (~2 min). Done.

> Tighter CORS (optional): go to the API service → Environment → set
> `CORS_ORIGINS` to your UI URL, e.g. `https://resume-analyzer-ui.onrender.com`.
> The default `*` works for demos.

---

## Step 4 — Share the link

Copy the **frontend URL** from Render (the `resume-analyzer-ui` service) and
send it to anyone. They can upload a resume, paste a JD, and view results.

---

## Optional — Persistent history with MongoDB Atlas

By default the API uses in-memory storage, so resume history clears when
Render sleeps the service. To keep history forever:

1. Create a **free** cluster at [cloud.mongodb.com](https://cloud.mongodb.com).
2. Database Access → add a user.
3. Network Access → allow `0.0.0.0/0` (anywhere). For a demo this is fine.
4. Connect → Drivers → copy the connection string. It looks like:
   `mongodb+srv://user:pass@cluster0.xxxxx.mongodb.net/?retryWrites=true&w=majority`
5. In Render → `resume-analyzer-api` → Environment → edit `MONGODB_URL` and
   paste the string. Save. Render redeploys and history now persists.

---

## Updating after deploy

Any `git push` to `main` triggers Render to rebuild and redeploy both
services automatically (that's what `autoDeploy: true` does in
`render.yaml`).

---

## Troubleshooting

**UI loads but shows "API is not reachable"**
- `VITE_API_URL` in the UI service is wrong/missing. Fix it, save, wait for
  the auto-rebuild.

**Uploading a resume fails with CORS error**
- Set `CORS_ORIGINS` on the API service to your UI URL (or `*` for demos)
  and save.

**API cold start is slow**
- Expected on free tier. First call after 15 min idle takes ~30–60 s.
  Subsequent calls are fast.

**API build keeps failing with out-of-memory**
- The free plan has 512 MB RAM. Building should still fit, but if not,
  upgrade the API service to Starter ($7/mo) and redeploy.
