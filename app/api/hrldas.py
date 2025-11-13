# app/api/hrldas.py

import os
import time
from flask_restx import Namespace, Resource
from app.tasks.hrldas_tasks import run_hrldas_task
from flask import send_file
from functools import wraps
from flask import request

ns = Namespace("hrldas", description="HRLDAS Model Endpoints", security="apikey")

BASE_JOBS = "/home/utreeweb/api/jobs"


API_KEY = os.getenv("UTREE_API_KEY")

def require_api_key(f):
    @wraps(f)
    def decorated(*args, **kwargs):
        key = request.args.get("api_key")
        if key != API_KEY:
            return {"error": "Unauthorized"}, 401
        return f(*args, **kwargs)
    return decorated
# ---------------------------------------------------------
# POST /submit
# ---------------------------------------------------------
@ns.route("/submit")
class HrldasSubmit(Resource):
    @require_api_key
    def post(self):
        job_id = str(int(time.time() * 1000))
        task = run_hrldas_task.apply_async(args=[job_id])

        return {
            "job_id": job_id,
            "task_id": task.id,
            "status": "queued"
        }


# ---------------------------------------------------------
# GET /status/<job_id>
# ---------------------------------------------------------
@ns.route("/status/<string:job_id>")
class HrldasStatus(Resource):
    @require_api_key
    def get(self, job_id):
        status_file = f"{BASE_JOBS}/{job_id}/status.log"

        if not os.path.exists(status_file):
            return {"job_id": job_id, "status": "not_found"}

        with open(status_file, "r") as f:
            last = f.readlines()[-1].strip()

        return {"job_id": job_id, "status": last}


# ---------------------------------------------------------
# GET /results/<job_id>
# ---------------------------------------------------------
@ns.route("/results/<string:job_id>")
class HrldasResults(Resource):
    def get(self, job_id):
        outdir = f"{BASE_JOBS}/{job_id}/output"

        if not os.path.exists(outdir):
            return {"job_id": job_id, "error": "no_output"}

        return {
            "job_id": job_id,
            "files": os.listdir(outdir)
        }


# ---------------------------------------------------------
# GET /running
# ---------------------------------------------------------
@ns.route("/running")
class HrldasRunning(Resource):
    def get(self):
        if not os.path.exists(BASE_JOBS):
            return {"jobs": []}

        jobs = [
            jid for jid in os.listdir(BASE_JOBS)
            if os.path.exists(f"{BASE_JOBS}/{jid}/status.log")
        ]
        return {"jobs": jobs}


# ---------------------------------------------------------
# GET /stages
# ---------------------------------------------------------
@ns.route("/stages")
class HrldasStages(Resource):
    def get(self):
        return {
            "QUEUED": "Job submitted",
            "RUNNING": "Currently executing",
            "DONE": "Results ready",
            "FAILED": "Job failed",
        }


# ---------------------------------------------------------
# GET /steps
# ---------------------------------------------------------
@ns.route("/steps")
class HrldasSteps(Resource):
    def get(self):
        return {
            "HRLDAS_1": "Initialization",
            "HRLDAS_2": "Forcing preparation",
            "HRLDAS_3": "Model execution",
            "HRLDAS_4": "Output postprocessing",
        }


# ============================================================
# GET /geotiff/<job_id>
# ============================================================
@ns.route("/geotiff/<string:job_id>")
class HrldasGeoTIFF(Resource):
    @require_api_key
    def get(self, job_id):
        tiff_path = f"/home/utreeweb/api/jobs/{job_id}/output/T2_from_hrldas_cog.tif"

        if not os.path.exists(tiff_path):
            return {
                "job_id": job_id,
                "error": "GeoTIFF not found"
            }, 404

        return send_file(
            tiff_path,
            mimetype="image/tiff",
            as_attachment=False
        )