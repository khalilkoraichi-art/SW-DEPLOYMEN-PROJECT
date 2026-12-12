# ESOF401 Final Assignment - Deploy and Observe

**Student:** Khalil Koraichi - 20232022092
**Course:** ESOF401 Software Deployment and Maintenance (2026-27)

A small **unit converter API** (Python / Flask) that is packaged with Docker, built and tested automatically with GitHub Actions, and made observable with Prometheus + Grafana (metrics) and Grafana Loki (logs, bonus).

![Architecture](docs/architecture.png)

## Tools used

| Phase | Tool | Role |
|---|---|---|
| Packaging | Docker + Docker Compose | `Dockerfile` builds the app image; `docker-compose.yml` starts the whole stack |
| Deployment (CI/CD) | GitHub Actions | `.github/workflows/ci.yml`: build -> test -> package, pushes the image to GHCR |
| Monitoring | Prometheus + Grafana | scrapes `/metrics`, dashboard with 5 panels, alert rules |
| Logging (bonus) | Grafana Loki + Alloy | collects the app's JSON logs, searchable by text and by level |

## The application

| Endpoint | Description |
|---|---|
| `GET /health` | health check, returns status and student ID |
| `GET /units` | lists supported units |
| `GET /convert?value=10&from=km&to=mi` | converts length (m, km, mi, ft) and mass (g, kg, lb, oz) |
| `GET /report` | simulates a slow job (0.3-2 s) that fails ~30% of the time (used to produce slow requests and errors) |
| `GET /metrics` | Prometheus metrics |

Logs are structured JSON (`INFO`, `WARNING`, `ERROR`) and include the student ID.

## How to run everything

**Requirements:** Docker Desktop (running), Git.

```bash
git clone https://github.com/khalilkoraichi-art/SW-DEPLOYMEN-PROJECT.git
cd SW-DEPLOYMEN-PROJECT
```

1. Create a file named `.env` in the project root (it is git-ignored, never commit it):
   ```
   STUDENT_ID=20232022092
   ```
2. Start the stack:
   ```bash
   docker compose up --build
   ```
3. Open the services:

| Service | URL | Login |
|---|---|---|
| App | http://localhost:5000/health | - |
| Prometheus | http://localhost:9090/targets | - |
| Grafana | http://localhost:3000 | `admin` / `admin` (skip the password change) |
| Loki (via Grafana Explore) | Grafana -> Explore -> select **Loki** | - |

4. Generate traffic (Windows PowerShell):
   ```powershell
   powershell -ExecutionPolicy Bypass -File .\traffic.ps1
   ```
   Or just refresh `/convert?...` and `/report` in the browser a few times.

5. Look at the results:
   - **Dashboard:** Grafana -> Dashboards -> *Converter App Monitoring*
   - **Alerts:** http://localhost:9090/alerts (`HighErrorRate`, `AppDown`)
   - **Logs:** Grafana -> Explore -> Loki, for example:
     - `{container="converter-app"}` all logs
     - `{container="converter-app", level="ERROR"}` filter by level
     - `{container="converter-app"} |= "report"` text search

Stop everything with `Ctrl+C`, then `docker compose down`.

## Run the tests locally (optional)

```bash
pip install -r requirements.txt
pytest -v
```

## CI/CD pipeline

`.github/workflows/ci.yml` runs on every push to `main`:

1. **Build**: installs dependencies and checks that the app compiles
2. **Test**: runs `pytest`
3. **Package**: builds the Docker image and pushes it to GitHub Container Registry (`ghcr.io/khalilkoraichi-art/sw-deploymen-project`)

No secrets are stored in the repository; the pipeline uses the automatic `GITHUB_TOKEN`.

## Repository structure

```
.
├── app.py                         # Flask application
├── tests/test_app.py              # automated tests
├── pytest.ini
├── requirements.txt
├── Dockerfile
├── docker-compose.yml             # app + Prometheus + Grafana + Loki + Alloy
├── traffic.ps1                    # traffic generator
├── .github/workflows/ci.yml       # CI/CD pipeline
├── prometheus/
│   ├── prometheus.yml             # scrape configuration
│   └── alerts.yml                 # alert rules
├── grafana/
│   ├── provisioning/              # datasources (Prometheus, Loki) + dashboard loader
│   └── dashboards/converter.json  # dashboard (5 panels)
├── loki/loki-config.yml           # Loki storage and schema
├── alloy/config.alloy             # log collection pipeline
└── docs/architecture.png
```

## AI assistance

AI (Claude) was used to help understand the tools and debug setup problems. All configuration was run and tested on my own machine with my own application. See the report for details.
