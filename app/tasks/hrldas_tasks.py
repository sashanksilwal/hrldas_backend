# app/tasks/hrldas_tasks.py

import subprocess
import os
from server import celery_app as celery
HRLDAS_SCRIPT = "/home/utreeweb/api/scripts/run_hrldas_pipeline.sh"
JOBS_BASE = "/home/utreeweb/api/jobs"


@celery.task(name="app.tasks.hrldas_tasks.run_hrldas_task", bind=True)
def run_hrldas_task(self, job_id):

    job_dir = os.path.join(JOBS_BASE, job_id)
    os.makedirs(job_dir, exist_ok=True)

    process = subprocess.Popen(
        [HRLDAS_SCRIPT, job_dir],
        stdout=subprocess.PIPE,
        stderr=subprocess.PIPE,
        text=True
    )

    for line in process.stdout:
        print(f"[HRLDAS] {line.strip()}")

    stdout, stderr = process.communicate()

    return {
        "job_id": job_id,
        "return_code": process.returncode,
        "stdout": stdout,
        "stderr": stderr
    }
