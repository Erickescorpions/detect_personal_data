from sqlalchemy import text
# from app.application.use_cases.process_ig import process_ig
from app.domain.models.finding_type import FindingType
from app.domain.models.severity import Severity
from app.extensions import executor
from app.database.extensions import db
from app.infrastructure.persistence.analysis_sheet_store import (
    get_all,
    get_analysis,
    get_analysis_sheets,
)
from app.infrastructure.persistence.job_store import create_job, get_job
from app.infrastructure.persistence.report_serializer import ReportSerializer
from flask import render_template, Blueprint
from flask import request, jsonify, current_app, send_file
from werkzeug.utils import secure_filename
import os
import uuid

import logging

logger = logging.getLogger(__name__)


main_bp = Blueprint("main", __name__)


@main_bp.route("/ig/validacion")
def validacion():
    maintenance_mode = current_app.config["MAINTENANCE_MODE"]
    logger.debug(f"Maintenance mode: {maintenance_mode}")
    return render_template(
        "ig/validacion.html",
        maintenance_mode=maintenance_mode,
    )


ALLOWED_EXTENSIONS = ["xlsx", "xlsm"]


def allowed_extension(filename):
    logger.debug(f"Checking if file is allowed: {filename}")
    return "." in filename and filename.rsplit(".", 1)[1].lower() in ALLOWED_EXTENSIONS


# @main_bp.route("/ig/analize", methods=["POST"])
# def analize():

#     if "file" not in request.files:
#         return jsonify({"error": "No se adjunto un archivo para analizar"}), 400

#     file = request.files["file"]
#     if file.filename == "":
#         return jsonify({"error": "No se selecciono un archivo valido"}), 400

#     if not allowed_extension(file.filename):
#         return (
#             jsonify(
#                 {
#                     "error": "No es una extension valida, se requiere: "
#                     + ", ".join(ALLOWED_EXTENSIONS)
#                 }
#             ),
#             400,
#         )

#     job_id = str(uuid.uuid4())
#     # guardamos el archivo provisionalmente
#     filename = f"{job_id}_{secure_filename(file.filename)}"
#     file_path = os.path.join(current_app.config["UPLOAD_FOLDER"], filename)
#     os.makedirs(current_app.config["UPLOAD_FOLDER"], exist_ok=True)
#     file.save(file_path)

#     try:
#         create_job(job_id, file_path)
#     except Exception as e:
#         return jsonify({"error": str(e)}), 400

#     temp_folder = current_app.config["TEMP_FOLDER"]
#     os.makedirs(temp_folder, exist_ok=True)

#     executor.submit(
#         process_ig,
#         current_app._get_current_object(),
#         job_id,
#         file_path,
#         filename,
#         temp_folder,
#     )

#     return jsonify({"job_id": job_id}), 202


@main_bp.route("/ig/status/<job_id>")
def job_status(job_id):
    job = get_job(job_id)

    if not job:
        return jsonify({"error": "Job no encontrado"}), 404

    return jsonify({"status": job.status, "error_message": job.error_message})


@main_bp.route("/ig/download/<job_id>")
def download(job_id):
    job = get_job(job_id)

    if not job or job.status != "done":
        return jsonify({"error": "Archivo no disponible"}), 404

    return send_file(job.output_path, as_attachment=True)


@main_bp.route("/ig/reporte/<job_id>")
def reporte(job_id):
    job = get_job(job_id)

    if not job:
        return render_template("errors/404.html"), 404

    if job.status == "error":
        return render_template("errors/analysis_error.html")

    if job.status == "processing":
        return render_template("errors/analysis_processing.html")

    sheets = get_analysis_sheets(job.id)

    if not sheets:
        return render_template("errors/report_expired.html"), 410

    selected_sheet_id = request.args.get("id", None, type=int)
    sheet_report_db = get_analysis(job.id, selected_sheet_id)

    if sheet_report_db:
        sheet_report = (
            ReportSerializer.deserialize_sheet(sheet_report_db.report)
            if sheet_report_db.report
            else None
        )
    else:
        sheet_report = None

    return render_template(
        "ig/download.html",
        job_id=job_id,
        sheets=sheets,
        selected_sheet_id=sheet_report_db.id,
        sheet_report=sheet_report,
        Severity=Severity,
        FindingType=FindingType,
    )


@main_bp.route("/ig/ubicacion-especifica/<job_id>")
def ubicacion_especifica(job_id):
    job = get_job(job_id)

    if not job or job.status != "done":
        return jsonify({"error": "Archivo no disponible"}), 404

    # obtenemos los reportes por hoja
    analysis_sheets = get_all(job.id)

    report = ReportSerializer.deserialize(
        {"sheet_reports": [a.report for a in analysis_sheets if a.report is not None]}
    )

    return render_template(
        "ig/download.html",
        job_id=job_id,
        report=report,
        Severity=Severity,
        FindingType=FindingType,
    )


@main_bp.route("/")
def home():
    return render_template("home.html")


@main_bp.route("/test")
def test():
    return render_template("test.html")


@main_bp.route("/health")
def health():
    try:
        db.session.execute(text("SELECT 1"))
        return {"status": "ok", "database": "ok"}, 200
    except Exception:
        return {"status": "error", "database": "error"}, 503
