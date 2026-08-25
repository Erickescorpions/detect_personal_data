from app.extensions import db
from app.infrastructure.persistence.models.analysis_model import AnalysisSheetsModel
from sqlalchemy import null


def save_analysis_sheet(sheet_name, report, order, analysis_id, area_producer_id):
    analysis_sheet = AnalysisSheetsModel(
        analysis_id=analysis_id,
        area_producer_id=area_producer_id,
        sheet_name=sheet_name,
        report=null() if report is None else report,
        order=order,
    )

    db.session.add(analysis_sheet)
    db.session.commit()

    return analysis_sheet


def get_all(analysis_id):
    return (
        AnalysisSheetsModel.query.filter_by(analysis_id=analysis_id)
        .order_by(AnalysisSheetsModel.order)
        .all()
    )


def get_analysis(analysis_id, sheet_id):
    return (
        AnalysisSheetsModel.query.filter_by(
            id=sheet_id,
            analysis_id=analysis_id,
        )
        .filter(AnalysisSheetsModel.report.isnot(None))
        .first()
    )


def get_analysis_sheets(analysis_id):
    return (
        AnalysisSheetsModel.query.with_entities(
            AnalysisSheetsModel.id, AnalysisSheetsModel.sheet_name
        )
        .filter_by(analysis_id=analysis_id)
        .filter(AnalysisSheetsModel.report.isnot(None))
        .order_by(AnalysisSheetsModel.order)
        .all()
    )
