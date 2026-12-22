# ESOF401 Final Assignment – Deploy and Observe

**Student:** Khalil Koraichi – 20232022092  
**Course:** ESOF401 Software Deployment and Maintenance (2026–27)

A small **unit converter API** (Python / Flask) packaged with Docker, built and tested automatically with GitHub Actions, and made observable with Prometheus + Grafana (metrics) and Grafana Loki (logs, bonus).

![Architecture](docs/architecture.png)

## Tools Used

| Phase | Tool | Role |
|---|---|---|
| Packaging | Docker + Docker Compose | `Dockerfile` builds the app image; `docker-compose.yml` starts the whole stack |
| Deployment (CI/CD) | GitHub Actions | `.github/workflows/ci.yml`: build → test → package; pushes the image to GHCR on pushes to `main` |
| Monitoring | Prometheus + Grafana | Scrapes `/metrics`, provides a dashboard with 5 panels and alert rules |
| Logging (bonus) | Grafana Loki + Alloy | Collects the app's JSON logs, searchable by text and by level |

## The Application

| Endpoint | Description |
|---|---|
| `GET /health` | Health check; returns status and student ID |
| `GET /units` | Lists supported units |
| `GET /convert?value=10&from=km&to=mi` | Converts length (m, km, mi, ft) and mass (g, kg, lb, oz) |
| `GET /report` | Simulates a slow job (0.3–2 seconds) that fails approximately 30% of the time; used to generate slow requests and errors |
| `GET /metrics` | Exposes Prometheus metrics |

Logs are structured JSON (`INFO`, `WARNING`, `ERROR`) and include the student ID.

## How to Run Everything

**Requirements:** Docker Desktop (running) and Git.

Clone the repository:

```bash
git clone https://github.com/khalilkoraichi-art/SW-DEPLOYMEN-PROJECT.git
cd SW-DEPLOYMEN-PROJECT
```

1. Create a file named `.env` in the project root. This file is Git-ignored and must not be committed.

```env
STUDENT_ID=20232022092
```

2. Start the stack:

```bash
docker compose up --build
```

3. Open the services:

| Service | URL | Login |
|---|---|---|
| App | http://localhost:5000/health | — |
| Prometheus | http://localhost:9090/targets | — |
| Grafana | http://localhost:3000 | Use the configured Grafana administrator credentials |
| Loki | Grafana → Explore → select Loki | — |

4. Generate traffic (Windows PowerShell):

```powershell
powershell -ExecutionPolicy Bypass -File .\traffic.ps1
```

Alternatively, refresh `/convert?...` and `/report` in your browser several times.

5. Inspect the results:

- **Dashboard:** Grafana → Dashboards → *Converter App Monitoring*
- **Alerts:** http://localhost:9090/alerts (`HighErrorRate`, `AppDown`)
- **Logs:** Grafana → Explore → Loki. Example queries:

```logql
{container="converter-app"}
{container="converter-app", level="ERROR"}
{container="converter-app"} |= "report"
```

Stop the stack with `Ctrl+C`, then run:

```bash
docker compose down
```

Named volumes preserve monitoring data when containers are stopped this way. Do not use `docker compose down -v` unless you intentionally want to delete the persistent data.

## Run the Tests Locally (Optional)

```bash
pip install -r requirements.txt
python -m pytest -v
```

## CI/CD Pipeline

`.github/workflows/ci.yml` runs on:

- Pushes to `main`.
- Pull requests targeting `main`.

The pipeline has three jobs:

1. **Build:** Installs dependencies and checks that the application compiles.
2. **Test:** Runs the automated pytest suite.
3. **Package:** Builds the Docker image and pushes it to GitHub Container Registry (GHCR) on pushes to `main`.

Image repository:

`ghcr.io/khalilkoraichi-art/sw-deploymen-project`

No personal access tokens or other manually configured secrets are stored in the repository. The workflow uses GitHub's automatic `GITHUB_TOKEN`.

## Repository Structure

```text
.
├── app.py                         # Flask application
├── tests/test_app.py              # Automated tests
├── pytest.ini
├── requirements.txt
├── Dockerfile
├── docker-compose.yml             # App + Prometheus + Grafana + Loki + Alloy
├── traffic.ps1                    # Traffic generator
├── .github/workflows/ci.yml       # CI/CD pipeline
├── prometheus/
│   ├── prometheus.yml              # Scrape configuration
│   └── alerts.yml                  # Alert rules
├── grafana/
│   ├── provisioning/               # Data sources and dashboard loader
│   └── dashboards/converter.json   # Dashboard (5 panels)
├── loki/loki-config.yml            # Loki storage and schema
├── alloy/config.alloy              # Log collection pipeline
└── docs/architecture.png
```

## AI Assistance

AI (Claude) was used to help understand the tools and debug setup problems. All configuration was run and tested on my own machine with my own application. See the report for details.
