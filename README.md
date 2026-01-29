# Qualifying Offer Calculator

React (Vite) + FastAPI app that fetches the latest salary sheet from `https://questionnaire-148920.appspot.com/swe/data.html`, parses + validates the HTML server-side, computes the MLB qualifying offer (average of the top `N` salaries), and returns clean JSON for the React frontend to render.

## Prerequisites

- Git
- Node.js 18+ (or newer)
- Python 3.10+ (recommended: 3.11+)

## Clone and open the project

```bash
git clone <YOUR_GITHUB_REPO_URL>
cd <repo-folder>
```

Open in your editor (example for VS Code):

```bash
code .
```

## Run locally (2 terminals)

### 1) Backend (FastAPI)

```bash
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r backend/requirements.txt
uvicorn backend.app.main:app --reload --port 8000
```

Windows (PowerShell) activate venv:

```powershell
.venv\Scripts\Activate.ps1
```

Backend endpoints:

- `GET /api/health`
- `GET /api/qualifying-offer?top_n=125&bin_count=10`

### 2) Frontend (React + Vite)

```bash
npm install
npm run dev
```

Open the printed URL (usually `http://localhost:5173`) in your browser.

## How the frontend talks to the backend

The Vite dev server proxies `/api/*` to `http://localhost:8000` (see `vite.config.js`), so the browser never needs to fetch/parse the HTML salary sheet directly.

## Configuration (optional)

Backend environment variables:

- `FRONTEND_ORIGINS` (comma-separated CORS allowlist). Defaults to `http://localhost:5173,http://127.0.0.1:5173`.
- `HTTP_TIMEOUT_S` (default: `15`).

## Tests (backend)

```bash
python -m pytest
```

## Build (optional)

```bash
npm run build
npm run preview
```

## Notes

- Salaries are cleaned by stripping non-digits and ignoring rows that don't yield a positive numeric value.
- If fewer than `top_n` valid salaries are found, the offer is averaged over the available top values.
- The backend returns a pre-binned histogram so the frontend can render the distribution without recomputing.
