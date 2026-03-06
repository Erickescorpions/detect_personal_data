from app.extensions import db

class AreaModel(db.Model):
    __tablename__ = 'areas'

    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(128))
    last_sent = db.Column(db.DateTime, nullable=True)
    total_shipments = db.Column(db.Integer, default=0)
