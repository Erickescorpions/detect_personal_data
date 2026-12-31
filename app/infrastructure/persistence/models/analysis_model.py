# from app.extensions import db


# class AnalysisModel(db.Model):
#     __tablename__ = "analysis_ig"

#     id = db.Column(db.String(36), primary_key=True)
#     area_id = db.Column(
#         db.Integer,
#         db.ForeignKey("areas.id"),
#         nullable=True,
#     )
#     file = db.Column(db.String(128), nullable=True)

#     row_count = db.Column(db.Integer, nullable=True)
#     error_count = db.Column(db.Integer, nullable=True)

#     status = db.Column(db.String(16), nullable=False)

#     output_path = db.Column(db.String(255), nullable=True)

#     created_at = db.Column(db.DateTime, nullable=False)
#     finished_at = db.Column(db.DateTime, nullable=True)

#     error_message = db.Column(db.Text, nullable=True)
#     error_type = db.Column(db.String(50), nullable=True)

#     sheets = db.relationship(
#         "AnalysisSheetsModel",
#         back_populates="analysis",
#     )


# class AnalysisSheetsModel(db.Model):
#     __tablename__ = "analysis_sheets_ig"

#     id = db.Column(db.Integer, primary_key=True)

#     analysis_id = db.Column(
#         db.String(36),
#         db.ForeignKey("analysis_ig.id"),
#         nullable=False,
#     )

#     area_producer_id = db.Column(
#         db.Integer,
#         db.ForeignKey("areas_producers.id"),
#         nullable=True,
#     )

#     row_count = db.Column(db.Integer, nullable=True)
#     error_count = db.Column(db.Integer, nullable=True)

#     sheet_name = db.Column(db.String(128), nullable=True)
#     report = db.Column(db.JSON, nullable=True)
#     order = db.Column(db.Integer, nullable=False)

#     analysis = db.relationship(
#         "AnalysisModel",
#         back_populates="sheets",
#     )
