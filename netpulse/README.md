# NetPulse — Network Packet Analyzer & Traffic Monitoring Platform

NetPulse is a full-stack, real-time network monitoring platform: a lightweight
Wireshark-style console that captures live packets, decodes protocols, stores
metadata, evaluates traffic for anomalies, and streams everything to a
professional browser dashboard over WebSockets.

---

## Table of Contents

- [Overview](#overview)
- [Features](#features)
- [Architecture](#architecture)
- [Folder Structure](#folder-structure)
- [Prerequisites](#prerequisites)
- [PostgreSQL Setup](#postgresql-setup)
- [Environment Variables](#environment-variables)
- [Running the Backend](#running-the-backend)
- [Running the Frontend](#running-the-frontend)
- [API Documentation](#api-documentation)
- [Screenshots](#screenshots)
- [Future Improvements](#future-improvements)

---

## Overview

NetPulse pairs a **FastAPI + Scapy** backend with a **vanilla HTML/CSS/JS**
frontend styled as a NOC (Network Operations Center) console — deep navy
panels, a cyan "signal" accent, and monospace data readouts.

The backend sniffs live traffic in a background thread, extracts protocol
metadata only (never payloads), persists it to PostgreSQL, evaluates a
rules-based alert engine on every packet, and pushes packets/stats/alerts to
connected browsers over a single `/ws/live` WebSocket. The frontend is six
static pages — no build step, no framework — talking to the backend via the
Fetch API and Chart.js.

## Features

**Live Dashboard** — total packets, packets/sec, active connections, total
bandwidth, top protocols, top source/destination IPs, latest alerts, and a
live-updating recent-packets ticker, all pushed over WebSockets.

**Packet Capture** — Scapy-based sniffer decoding TCP, UDP, HTTP, DNS, ICMP,
and ARP. Extracts timestamp, source/destination IP, protocol, ports, size,
TTL, and TCP flags. Payloads are never stored.

**Packet Search & Filters** — filter by source/destination IP, protocol,
ports, packet size, and time range, with sorting and pagination.

**Traffic Statistics** — protocol counters, average/largest/smallest packet
size, packets-per-second, bytes-per-second, and active connections, rendered
with Chart.js.

**Historical Analytics** — 1‑hour / 24‑hour / 7‑day views of traffic trends,
protocol distribution, peak traffic time, and top IPs, built from periodic
statistics snapshots.

**Live Alert System** — rules for high bandwidth, excessive packets/sec, DNS
floods, large packets, ICMP floods, and too-many-connections-per-IP, each with
a cooldown window to avoid spam. Alerts appear instantly via toast + a
notification bell popover.

**Report Export** — PDF (ReportLab) and CSV exports covering capture range,
packet statistics, protocol distribution, top IPs, and alert summary.

## Architecture

```
┌─────────────┐     ┌──────────────────────────────────────────────┐
│   Browser   │◄───►│                FastAPI App                   │
│  (frontend) │     │                                                │
│             │     │  ┌────────────┐   ┌───────────┐   ┌─────────┐  │
│  REST calls │────►│  │ API Routers│──►│  Services │──►│PostgreSQL│  │
│  (Fetch)    │     │  └────────────┘   └───────────┘   └─────────┘  │
│             │     │        ▲                                       │
│  WebSocket  │◄────┼────────┘                                       │
│  /ws/live   │     │  ┌──────────────┐   ┌───────────────┐          │
└─────────────┘     │  │ Alert Engine │◄──│ Packet Sniffer│◄── NIC   │
                     │  └──────────────┘   │   (Scapy,      │          │
                     │                     │  background    │          │
                     │                     │  thread)       │          │
                     │                     └───────────────┘          │
                     └──────────────────────────────────────────────┘
```

The sniffer runs on its own daemon thread so it never blocks the asyncio
event loop. Captured packets are hashed through a metadata parser, persisted,
evaluated by the in-memory alert engine, and broadcast to every connected
WebSocket client via `asyncio.run_coroutine_threadsafe`.

## Folder Structure

```
netpulse/
├── backend/
│   ├── app/
│   │   ├── main.py                  # FastAPI entrypoint, startup/shutdown wiring
│   │   ├── config.py                # Settings (env-driven)
│   │   ├── database.py              # SQLAlchemy engine/session/Base
│   │   ├── models/                  # user, packet, statistics, alert
│   │   ├── schemas/                 # Pydantic request/response models
│   │   ├── api/                     # auth, dashboard, packets, statistics,
│   │   │                            #   analytics, alerts, reports routers
│   │   ├── services/                # business logic (DB queries, auth)
│   │   ├── websocket/               # connection manager + /ws/live route
│   │   ├── capture/                 # Scapy sniffer + protocol parser
│   │   ├── alerts/                  # rule thresholds + sliding-window engine
│   │   ├── reports/                 # PDF (ReportLab) / CSV generators
│   │   ├── middleware/              # JWT auth dep, logging, error handlers
│   │   └── utils/                   # logger, security (JWT/bcrypt), helpers
│   ├── requirements.txt
│   └── .env.example
├── frontend/
│   ├── login.html
│   ├── dashboard.html
│   ├── packets.html                 # Packet Explorer
│   ├── analytics.html
│   ├── alerts.html
│   ├── reports.html
│   ├── settings.html
│   └── assets/
│       ├── css/  (style.css, components.css, dark-mode.css)
│       ├── js/   (api, websocket, charts, common, auth, dashboard,
│       │          packets, analytics, alerts, reports, settings, utils)
│       └── images/
└── README.md
```

## Prerequisites

- Python 3.12
- PostgreSQL 14+
- A modern browser
- Packet capture requires elevated privileges (root, or `CAP_NET_RAW` /
  `CAP_NET_ADMIN` on the Python interpreter) since Scapy opens a raw socket

## PostgreSQL Setup

```bash
# 1. Create the database and user
sudo -u postgres psql
CREATE DATABASE netpulse_db;
CREATE USER netpulse_user WITH PASSWORD 'netpulse_pass';
GRANT ALL PRIVILEGES ON DATABASE netpulse_db TO netpulse_user;
\q
```

Tables are created automatically on first backend startup via
`Base.metadata.create_all()` — no manual migration step is required for a
fresh install. (Alembic is included in requirements for future schema
migrations.)

## Environment Variables

Copy `backend/.env.example` to `backend/.env` and adjust:

| Variable | Description | Default |
|---|---|---|
| `DATABASE_URL` | PostgreSQL connection string | `postgresql://netpulse_user:netpulse_pass@localhost:5432/netpulse_db` |
| `SECRET_KEY` | JWT signing secret — **change in production** | dev placeholder |
| `ACCESS_TOKEN_EXPIRE_MINUTES` | JWT lifetime | `60` |
| `CORS_ORIGINS` | Comma-separated allowed origins for the frontend | `http://localhost:5500,...` |
| `CAPTURE_INTERFACE` | Network interface to sniff (`eth0`, `en0`, `any`, …) | `eth0` |
| `CAPTURE_ENABLED` | Disable capture for dev without root privileges | `true` |
| `ALERT_BANDWIDTH_BPS` / `ALERT_PPS_THRESHOLD` / etc. | Alert rule thresholds | see `.env.example` |

## Running the Backend

```bash
cd backend
python -m venv venv
source venv/bin/activate          # Windows: venv\Scripts\activate
pip install -r requirements.txt

cp .env.example .env              # then edit DATABASE_URL, SECRET_KEY, etc.

# Packet capture needs raw-socket privileges:
sudo venv/bin/uvicorn app.main:app --reload --host 0.0.0.0 --port 8000

# ...or, without root, disable capture for API/dashboard development:
CAPTURE_ENABLED=false uvicorn app.main:app --reload --port 8000
```

The API is now live at `http://localhost:8000`, with interactive docs at
`http://localhost:8000/docs`.

## Running the Frontend

The frontend is static HTML/CSS/JS — no build step. Serve it with any static
file server, e.g.:

```bash
cd frontend
python -m http.server 5500
```

Then open `http://localhost:5500/login.html`, register an account, and sign
in. The frontend auto-detects the backend at `http://localhost:8000`.

## API Documentation

All endpoints except `/api/auth/*` and `/api/health` require a JWT bearer
token obtained from `POST /api/auth/login`.

| Method | Path | Description |
|---|---|---|
| `POST` | `/api/auth/register` | Create a new user |
| `POST` | `/api/auth/login` | Obtain a JWT access token |
| `GET` | `/api/dashboard` | Aggregated live dashboard snapshot |
| `GET` | `/api/packets` | Recent packets (limit query param) |
| `GET` | `/api/packets/search` | Filtered, sorted, paginated packet search |
| `GET` | `/api/statistics` | Live traffic counters (last 5 minutes) |
| `GET` | `/api/analytics?range=1h\|24h\|7d` | Historical trend/analytics data |
| `GET` | `/api/alerts` | List alerts (optional `severity` filter) |
| `GET` | `/api/reports/pdf?range=...` | Download a PDF traffic report |
| `GET` | `/api/reports/csv?range=...` | Download a CSV traffic report |
| `WS` | `/ws/live` | Live packet / stats / alert push stream |

Full interactive documentation (OpenAPI/Swagger) is available at `/docs`
once the backend is running.

## Screenshots

> _Add screenshots of the Dashboard, Packet Explorer, Analytics, and Alerts
> pages here once you have a live capture running._

- `docs/screenshots/dashboard.png`
- `docs/screenshots/packet-explorer.png`
- `docs/screenshots/analytics.png`
- `docs/screenshots/alerts.png`

## Future Improvements

- Role-based access control (viewer vs. admin) beyond the existing
  `is_admin` flag
- Configurable, per-user alert thresholds stored in PostgreSQL instead of
  environment variables
- GeoIP enrichment for source/destination IPs on the dashboard
- Packet retention policies / automatic archival to cold storage
- Multi-interface capture with per-interface dashboards
- Alembic migration scripts for zero-downtime schema changes
- Dockerized deployment (explicitly out of scope for this build)

---

Built as a modular, production-style reference implementation: FastAPI +
Scapy + PostgreSQL on the backend, vanilla HTML/CSS/JS + Chart.js on the
frontend, connected end-to-end over REST and WebSockets.
