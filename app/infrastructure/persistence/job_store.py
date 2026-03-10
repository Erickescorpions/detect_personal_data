from datetime import datetime
from app.extensions import db
from app.infrastructure.persistence.models.analysis_model import AnalysisModel


def create_job(job_id):
    job = AnalysisModel(
        id=job_id,
        status="processing",
        created_at=datetime.now()
    )

    db.session.add(job)
    db.session.commit()


def update_job(job_id, **kwargs):
    job = AnalysisModel.query.get(job_id)

    if not job:
        return

    for key, value in kwargs.items():
        setattr(job, key, value)

    db.session.commit()


def get_job(job_id):
    job = AnalysisModel.query.get(job_id)

    if not job:
        return None

    return {
        "status": job.status
    }