# 🌳 U-Tree Backend — HRLDAS Simulation Microservice

This backend provides an asynchronous, containerized interface for running **HRLDAS/Noah-MP** micro-climate simulations on Purdue’s **Ferrari HPC**.  
It exposes a clean REST API that the U-Tree frontend uses to submit vegetation changes and retrieve updated temperature maps (GeoTIFF), LDASOUT files, and job status.

## 🚀 Core Features

### ✔ Asynchronous Job Execution
Uses **Celery** + **Redis** so long-running HRLDAS simulations do not block the API.

### ✔ HPC Integration
Jobs are processed directly on Ferrari’s filesystem using:
- `run_hrldas_pipeline.sh`
- Per‑job isolated run directories
- Updated geo_em files generated dynamically from frontend edits

### ✔ Containerized Architecture
Backend runs fully inside Docker:
- `flask_api` → REST API (Gunicorn + Flask‑RESTX)
- `celery_worker` → HRLDAS job executor
- `redis` → message broker + task backend

### ✔ Secure API Access
Frontend must supply an API key via:
```
?api_key=<key>
```

### ✔ Standardized Job Output
Each simulation produces:
- Patched namelists  
- LDASOUT files for all timesteps  
- `T2_from_hrldas_cog.tif` (COG GeoTIFF temperature map)

---

## 🗂 System Architecture

![U‑Tree Backend Architecture](assets/utree_backend_sim.drawio.png)

---

## 📦 Repository Structure

```
backend/
│
├── app/
│   ├── api/
│   │   └── hrldas.py          # All HRLDAS endpoints
│   ├── tasks/
│   │   └── hrldas_tasks.py    # Celery task wrapping run_hrldas_pipeline.sh
│   ├── config.py              # Environment-driven configuration
│   └── __init__.py
│
├── scripts/                   # Python + Bash pipeline code
│   └── run_hrldas_pipeline.sh
│
├── server.py                  # Flask app + Celery initialization
├── docker-compose.yml
├── Dockerfile
└── README.md
```

---

## 🔌 API Endpoints

### **Submit a job**
```
POST /api/v1/hrldas/submit?api_key=SECRET
```

### **Check status**
```
GET /api/v1/hrldas/status/<job_id>?api_key=SECRET
```

### **List output files**
```
GET /api/v1/hrldas/results/<job_id>?api_key=SECRET
```

### **Download GeoTIFF**
```
GET /api/v1/hrldas/geotiff/<job_id>?api_key=SECRET
```

All job data lives under:
```
/home/utreeweb/api/jobs/<job_id>/
```


---

## 🧱 Running the Backend

### Build + Start all services:
```bash
docker compose up --build -d
```

### Check logs:
```bash
docker logs flask_api
docker logs celery_worker
```

---

## 🧠 Notes
- The backend is designed to scale horizontally by increasing Celery concurrency or running multiple workers.
- No HRLDAS binaries or forcing data are stored in Docker—everything runs against Ferrari’s real filesystem via bind mounts.

---

## 🏁 Summary
This backend turns HRLDAS into a fully asynchronous, scalable, API-driven microservice suitable for powering city-scale climate simulations in U‑Tree.

