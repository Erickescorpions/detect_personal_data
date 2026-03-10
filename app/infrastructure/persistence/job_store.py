from datetime import datetime
from app.extensions import db
from app.infrastructure.persistence.models.analysis_model import AnalysisModel
from sqlalchemy.exc import SQLAlchemyError



def create_job(job_id):
    job = AnalysisModel(
        id=job_id,
        status="processing",
        created_at=datetime.now()
    )

    db.session.add(job)
    db.session.commit()


def update_job(job_id, **kwargs):
    job = db.session.get(AnalysisModel, job_id)

    if not job:
        return

    for key, value in kwargs.items():
        setattr(job, key, value)

    try:
        db.session.commit()
    except SQLAlchemyError as e:
        raise


def get_job(job_id):
    job = AnalysisModel.query.get(job_id)

    if not job:
        return None

    return {
        'status': job.status,
        'report': job.report,
        'output': job.output_path
    }