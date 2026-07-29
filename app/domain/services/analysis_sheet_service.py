from app.extensions import db
from app.infrastructure.persistence.models.analysis_model import AnalysisSheetsModel


def save_analysis_sheet(sheet_name, report, order, analysis_id, area_producer_id):
    analysis_sheet = AnalysisSheetsModel(
        analysis_id=analysis_id,
        area_producer_id=area_producer_id,
        sheet_name=sheet_name,
        report=report,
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
