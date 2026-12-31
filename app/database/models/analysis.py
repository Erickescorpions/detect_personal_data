from datetime import datetime, timezone
from app.database.extensions import db

class AnalysisModel(db.Model):
    __tablename__ = "analysis_ig"

    id = db.Column(db.String(36), primary_key=True)

    file_name = db.Column(
        db.String(255),
        nullable=False,
    )

    started_at = db.Column(
        db.DateTime,
        nullable=False,
        default=datetime.utcnow,
    )

    finished_at = db.Column(
        db.DateTime,
        nullable=True,
    )

    status = db.Column(
        db.Enum("processing", "done", "error"),
        nullable=False,
        default="processing",
    )

    total_rows_reviewed = db.Column(
        db.Integer,
        nullable=False,
        default=0,
    )

    total_sheets_analyzed = db.Column(
        db.Integer,
        nullable=False,
        default=0,
    )

    total_findings = db.Column(
        db.Integer,
        nullable=False,
        default=0,
    )

    result_file_path = db.Column(
        db.String(500),
        nullable=True,
    )

    sheets = db.relationship(
        "AnalysisSheetModel",
        back_populates="analysis",
        cascade="all, delete-orphan",
    )

    __table_args__ = (
        db.Index("idx_analysis_ig_status", "status"),
        db.Index("idx_analysis_ig_started_at", "started_at"),
    )
