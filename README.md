# Inbound Carrier Sales Automation

A full-stack proof of concept that automates **inbound carrier load sales** for a
freight brokerage. An AI voice agent answers calls from carriers, verifies them,
matches them to available loads, negotiates a rate, books the load, and logs the
outcome. This repository contains the **backend API**, a **custom metrics
dashboard**, and everything needed to run it locally or deploy it to the cloud.

> Demo brand used throughout the UI: "Acme Logistics" (a fictional broker).

## What it does

When a carrier calls in, the AI voice agent (configured on a voice-AI platform,
outside this repo) uses this backend to:

1. **Verify the carrier** by MC/DOT number against the FMCSA QCMobile API.
2. **Search available loads** by lane and equipment type.
3. **Pitch a load** and **negotiate** the rate (auto accept / counter / reject,
   up to a configurable number of rounds).
4. **Book** the agreed load (marking it unavailable).
5. **Log the call** — extracted data, outcome classification, and carrier
   sentiment — which powers the dashboard.

The **dashboard** (a separate React app) visualizes these metrics: total calls,
booking rate, average negotiated rate, outcome and sentiment breakdowns, call
volume over time, the live shipment inventory, and a recent-calls table.

## Architecture

```mermaid
flowchart LR
    Caller["Carrier (phone / web call)"] --> Agent["AI voice agent"]
    Agent -->|"x-api-key"| API["FastAPI backend"]
    Browser["Ops user"] --> Nginx["nginx (static dashboard)"]
    Nginx -->|"serves React app"| Browser
    Browser -->|"x-api-key, fetch"| API
    API --> DB[("SQLite")]
    API -->|"webKey"| FMCSA["FMCSA QCMobile API"]
```

The dashboard's nginx only serves static files; the browser calls the API
directly (CORS-enabled). The voice agent calls the same API as a set of tools.

## Tech stack

- **Backend:** Python 3.13, FastAPI, SQLAlchemy 2, Pydantic v2, SQLite, httpx
- **Frontend:** React 18, TypeScript, Vite, Tailwind CSS, Recharts
- **Containers:** Docker (`python:3.13-slim`, `node:20-alpine` + `nginx:alpine`)
- **Deploy target:** Railway (two services from one repo)

## Project structure

```
.
├── backend/                 FastAPI + SQLite API
│   ├── app/
│   │   ├── main.py          app factory, CORS, health, startup seeding
│   │   ├── config.py        env-driven settings
│   │   ├── database.py      SQLAlchemy engine/session
│   │   ├── models.py        loads, call_logs, carrier_verifications
│   │   ├── schemas.py       Pydantic request/response models + enums
│   │   ├── security.py      x-api-key dependency
│   │   ├── seed.py          mock loads (+ optional local sample calls)
│   │   ├── routers/         loads, carriers, metrics
│   │   └── services/        negotiation policy, FMCSA client
│   ├── tests/test_api.py    end-to-end endpoint tests
│   ├── requirements.txt
│   ├── Dockerfile
│   ├── entrypoint.sh
│   └── railway.json
└── frontend/                React + TypeScript dashboard
    ├── src/
    │   ├── App.tsx
    │   ├── api.ts           fetch wrapper (injects x-api-key)
    │   ├── components/      cards, charts, loads + recent-calls tables
    │   └── format.ts        formatting + color helpers
    ├── Dockerfile           multi-stage build -> nginx
    ├── nginx.conf
    └── railway.json
```

---

## Run it locally

You can run the stack **two ways**: directly with Python/Node (best for
development), or with Docker (mirrors production). Either works on a clean
machine.

### Prerequisites

- Option A (no Docker): Python 3.11+ and Node 18+
- Option B (Docker): Docker Desktop

### Option A - Run directly (Python + Node)

**1. Backend** (terminal 1):

```bash
cd backend
python3 -m venv .venv
source .venv/bin/activate          # Windows: .venv\Scripts\activate
pip install -r requirements.txt
uvicorn app.main:app --reload --port 8000
```

The API is now at `http://localhost:8000` (interactive docs at `/docs`). The
load board is seeded automatically on first start. The default API key is
`dev-secret-key`.

Optional - populate the dashboard with sample call data for a local demo:

```bash
python -m app.seed --calls
```

**2. Frontend** (terminal 2):

```bash
cd frontend
npm install
npm run dev
```

The dashboard is now at `http://localhost:5173` and talks to the API at
`http://localhost:8000` by default.

### Option B - Run with Docker

**1. Backend:**

```bash
docker build -t carrier-api ./backend
docker run -d --name carrier-api -p 8000:8000 \
  -e API_KEY=dev-secret-key \
  -e CORS_ORIGINS=http://localhost:8080 \
  carrier-api
```

**2. Frontend** (the API URL + key are baked in at build time):

```bash
docker build -t carrier-dashboard \
  --build-arg VITE_API_BASE_URL=http://localhost:8000 \
  --build-arg VITE_API_KEY=dev-secret-key \
  ./frontend
docker run -d --name carrier-dashboard -p 8080:8080 carrier-dashboard
```

Open `http://localhost:8080`. Optional sample data:
`docker exec carrier-api python -m app.seed --calls`.

Tear down with `docker rm -f carrier-api carrier-dashboard`.

---

## Environment variables

### Backend

| Variable | Default | Description |
| --- | --- | --- |
| `API_KEY` | `dev-secret-key` | Shared secret required in the `x-api-key` header |
| `MOCK_FMCSA` | `true` | Return deterministic mock verification (no external call) |
| `FMCSA_WEBKEY` | _(empty)_ | FMCSA QCMobile web key (required when `MOCK_FMCSA=false`) |
| `SQLITE_PATH` | `./app.db` (`/data/app.db` in Docker) | SQLite file location |
| `CORS_ORIGINS` | localhost dev origins | Comma-separated allowed dashboard origins |
| `NEGOTIATION_MAX_MARKUP` | `0.08` | Accept offers up to `loadboard_rate * (1 + markup)` |
| `NEGOTIATION_MAX_ROUNDS` | `3` | Max negotiation rounds before final reject |

### Frontend (inlined at build time)

| Variable | Default | Description |
| --- | --- | --- |
| `VITE_API_BASE_URL` | `http://localhost:8000` | Backend base URL |
| `VITE_API_KEY` | `dev-secret-key` | API key sent by the dashboard (must match `API_KEY`) |

---

## API reference

All business endpoints require the `x-api-key` header. `GET /health` is open.

| Method | Path | Purpose |
| --- | --- | --- |
| GET | `/health` | Liveness check (open) |
| GET | `/loads/search` | Search loads by `origin`, `destination`, `equipment_type`, `load_id`, `available_only` |
| POST | `/loads/negotiate` | Evaluate a carrier offer (accept / counter / reject) |
| POST | `/loads/book` | Mark a load booked (409 if already booked) |
| POST | `/carriers/verify` | Verify a carrier's MC/DOT via FMCSA (result is logged) |
| POST | `/metrics/log` | Upsert post-call data (keyed on `call_id`) |
| GET | `/metrics/dashboard` | Aggregated metrics for the dashboard |

### Examples

```bash
KEY=dev-secret-key
BASE=http://localhost:8000

# Search reefer loads
curl -s -H "x-api-key: $KEY" "$BASE/loads/search?equipment_type=Reefer"

# Negotiate (counter on round 1)
curl -s -H "x-api-key: $KEY" -H 'content-type: application/json' \
  -d '{"load_id":"L-1002","carrier_offer":1500,"negotiation_round":1}' \
  $BASE/loads/negotiate

# Verify a carrier
curl -s -H "x-api-key: $KEY" -H 'content-type: application/json' \
  -d '{"mc_number":"123456"}' $BASE/carriers/verify

# Log a call outcome
curl -s -H "x-api-key: $KEY" -H 'content-type: application/json' \
  -d '{"call_id":"abc","mc_number":"123456","load_id":"L-1001","loadboard_rate":1850,"negotiated_rate":1920,"negotiation_rounds":2,"sentiment":"Positive","call_outcome":"Booked"}' \
  $BASE/metrics/log

# Dashboard
curl -s -H "x-api-key: $KEY" $BASE/metrics/dashboard
```

---

## Database schema

SQLite, three tables (auto-created on startup):

- **`loads`** - the load board inventory: `load_id`, `origin`, `destination`,
  `pickup_datetime`, `delivery_datetime`, `equipment_type`, `loadboard_rate`,
  `notes`, `weight`, `commodity_type`, `num_of_pieces`, `miles`, `dimensions`,
  plus booking state (`booked`, `booked_at`, `booked_by_mc`, `agreed_rate`).
- **`call_logs`** - one row per call (`call_id` unique): carrier, load, rates,
  `negotiation_rounds`, `sentiment`, `call_outcome`, timestamps.
- **`carrier_verifications`** - an audit log of FMCSA verification attempts.

Only `loads` is seeded automatically; calls and verifications are created by real
traffic (the voice agent / API calls).

## Testing

```bash
cd backend
source .venv/bin/activate
pytest -v
```

Covers API-key enforcement, load search/filtering, the three negotiation
outcomes, booking + conflict handling, carrier verification, and the metrics
upsert + dashboard aggregation.

---

## Deployment (Railway)

The app deploys as **two services in one Railway project**, both built from this
repo's Dockerfiles. Railway builds the images and runs the containers; you push
code, not images. HTTPS is provided automatically.

Suggested service names (used in the reference variables below):
**`carrier-sales-api`** (backend) and **`carrier-sales-dashboard`** (frontend).

### 1. Create the project and the backend service

1. In Railway, create a new project from this GitHub repo.
2. Create a service named **`carrier-sales-api`**.
3. Set its **Root Directory** to `backend` (Settings -> Source). Railway detects
   `backend/Dockerfile` automatically.
4. Add a **Volume** mounted at `/data` (so the SQLite database persists across
   redeploys).
5. Under **Settings -> Networking**, generate a public domain.
6. Add these **Variables**:
   - `API_KEY` = a strong secret you generate
   - `MOCK_FMCSA` = `false`
   - `FMCSA_WEBKEY` = your FMCSA QCMobile web key
   - `SQLITE_PATH` = `/data/app.db`
   - `CORS_ORIGINS` = `https://${{ "carrier-sales-dashboard".RAILWAY_PUBLIC_DOMAIN }}`

### 2. Create the frontend service

1. Create a second service named **`carrier-sales-dashboard`** from the same repo.
2. Set its **Root Directory** to `frontend`.
3. Generate a public domain.
4. Add these **Variables** (passed to the Docker build as `--build-arg`s):
   - `VITE_API_BASE_URL` = `https://${{ "carrier-sales-api".RAILWAY_PUBLIC_DOMAIN }}`
   - `VITE_API_KEY` = `${{ "carrier-sales-api".API_KEY }}`

> Hyphenated service names must be quoted inside `${{ ... }}` references, as shown.
> These reference variables resolve automatically and update on redeploy, so you
> never hardcode URLs. Because `VITE_*` values are baked in at build time, the
> dashboard must be **redeployed** after the backend's domain first exists.

### 3. Deploy

Deploy the backend first (so its domain exists), then deploy/redeploy the
dashboard. Railway sets `PORT` automatically; the backend (uvicorn) and frontend
(nginx) already read it.

### Reproducing the deployment

The deployment is fully described by:
- `backend/Dockerfile` + `backend/railway.json`
- `frontend/Dockerfile` + `frontend/railway.json`
- the environment variables listed above

Any platform that builds a Dockerfile and injects build args (Render, Fly.io,
etc.) can host this the same way.

---

## Security

- Every business endpoint requires the `x-api-key` header (constant-time check).
- HTTPS/TLS is provided by the hosting platform.
- The dashboard ships the API key in its bundle (a known tradeoff for a static
  SPA). A production hardening step would put the dashboard behind user auth and a
  server-side proxy so the key stays server-side.
- FMCSA verification uses a server-side `webKey` that is never exposed to the
  browser.
