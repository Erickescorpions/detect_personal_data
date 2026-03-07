from threading import Lock

JOBS = {}
JOBS_LOCK = Lock()

def create_job(job_id):
    with JOBS_LOCK:
        JOBS[job_id] = {
            "status": "processing",
            "output": None,
            "error": None
        }

def update_job(job_id, **kwargs):
    with JOBS_LOCK:
        if job_id in JOBS:
            JOBS[job_id].update(kwargs)

def get_job(job_id):
    return JOBS.get(job_id)
