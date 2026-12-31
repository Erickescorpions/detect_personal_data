from app.database.extensions import db
from app.database.models import (
    AnalysisModel,
    AnalysisSheetModel,
)
from sqlalchemy import null, or_


def save_analysis_sheet(sheet_name, report, order, analysis_id, area_producer_id):
    analysis_sheet = AnalysisSheetModel(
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
        AnalysisSheetModel.query.filter_by(analysis_id=analysis_id)
        .order_by(AnalysisSheetModel.order)
        .all()
    )


def get_analysis(analysis_id, sheet_id):

    if sheet_id:
        return AnalysisSheetModel.query.filter_by(
            id=sheet_id,
            analysis_id=analysis_id,
        ).first()

    return (
        AnalysisSheetModel.query.filter_by(analysis_id=analysis_id)
        .order_by(AnalysisSheetModel.order)
        .first()
    )


def get_analysis_sheets(analysis_id):
    return (
        AnalysisSheetModel.query.with_entities(
            AnalysisSheetModel.id, AnalysisSheetModel.sheet_name
        )
        .filter_by(analysis_id=analysis_id)
        .order_by(AnalysisSheetModel.order)
        .all()
    )


def get_expired(expiration_date):
    return AnalysisModel.query.filter(
        AnalysisModel.finished_at.is_not(None),
        AnalysisModel.finished_at < expiration_date,
        AnalysisModel.status.in_(["done", "error"]),
        or_(
            AnalysisModel.file.is_not(None),
            AnalysisModel.output_path.is_not(None),
        ),
    ).all()


def delete_by_analysis_id(analysis_id):
    AnalysisSheetModel.query.filter_by(analysis_id=analysis_id).delete()


def clear_files(analysis_id):
    analysis = db.session.get(
        AnalysisModel,
        analysis_id,
    )

    if analysis:
        analysis.file = None
        analysis.output_path = None
