from app.extensions import db


class AnalysisModel(db.Model):
    __tablename__ = 'analysis_ig'

    id = db.Column(db.String(36), primary_key=True)

    area_id = db.Column(db.Integer, db.ForeignKey('areas.id'), nullable=True)
    file = db.Column(db.String(128), nullable=True)

    rows = db.Column(db.Integer, nullable=True)
    errors = db.Column(db.Integer, nullable=True)

    status = db.Column(db.String(16), nullable=False)

    created_at = db.Column(db.DateTime, nullable=False)
    finished_at = db.Column(db.DateTime, nullable=True)


class AnalysisSheetsModel(db.Model):
    __tablename__ = 'analysis_sheets_ig'

    id = db.Column(db.Integer, primary_key=True)
    analysis_id = db.Column(db.String(36), db.ForeignKey(
        'analysis_ig.id'), nullable=False)
    area_producer_id = db.Column(db.Integer, db.ForeignKey(
        'areas_producers.id'), nullable=False)
    rows = db.Column(db.Integer, nullable=False)
    errors = db.Column(db.Integer, nullable=False)
