
from app.database.extensions import db

class AnalysisSheetModel(db.Model):
    __tablename__ = "analysis_sheets_ig"

    id = db.Column(
        db.Integer,
        primary_key=True,
        autoincrement=True,
    )

    analysis_id = db.Column(
        db.String(36),
        db.ForeignKey(
            "analysis_ig.id",
            ondelete="CASCADE",
        ),
        nullable=False,
    )

    sheet_name = db.Column(
        db.String(128),
        nullable=False,
    )

    sheet_order = db.Column(
        db.Integer,
        nullable=False,
    )

    rows_reviewed = db.Column(
        db.Integer,
        nullable=False,
        default=0,
    )

    findings_count = db.Column(
        db.Integer,
        nullable=False,
        default=0,
    )

    analysis = db.relationship(
        "AnalysisModel",
        back_populates="sheets",
    )

    __table_args__ = (
        db.UniqueConstraint(
            "analysis_id",
            "sheet_order",
            name="uq_analysis_sheets_ig_order",
        ),
    )
