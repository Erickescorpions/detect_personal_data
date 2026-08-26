from datetime import datetime
from app.extensions import db
from app.infrastructure.persistence.models.analysis_model import AnalysisModel
from sqlalchemy.exc import SQLAlchemyError
from sqlalchemy import func

ACTIVE_JOBS_LIMIT = 10


def count_active_jobs():
    return AnalysisModel.query.filter(AnalysisModel.status.in_(["processing"])).count()


def create_job(job_id, file_path):
    if count_active_jobs() >= ACTIVE_JOBS_LIMIT:
        raise Exception(
            "El sistema tiene varios archivos en proceso en este momento. Por favor, intente nuevamente en unos minutos."
        )

    job = AnalysisModel(
        id=job_id, status="processing", created_at=datetime.now(), file=file_path
    )

    db.session.add(job)
    db.session.commit()


def update_job(job_id, **kwargs):
    job = db.session.get(AnalysisModel, job_id)

    if not job:
        return

    for key, value in kwargs.items():
        if key == "status" and value == "done":
            setattr(job, "finished_at", datetime.now())

        setattr(job, key, value)

    try:
        db.session.commit()
    except SQLAlchemyError as e:
        raise


def get_job(job_id):
    job = AnalysisModel.query.get(job_id)

    if not job:
        return None

    return job
    # return {

    #     'status': job.status,
    #     'report': job.report,
    #     'output': job.output_path
    # }
