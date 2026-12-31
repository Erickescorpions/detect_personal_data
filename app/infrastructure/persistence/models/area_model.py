# from app.extensions import db
# from sqlalchemy import func

# class AreaModel(db.Model):
#     __tablename__ = 'areas'

#     id = db.Column(db.Integer, primary_key=True)
#     name = db.Column(db.String(128), unique=True, nullable=False)
#     last_sent = db.Column(db.DateTime, nullable=True, default=func.now())
#     total_shipments = db.Column(db.Integer, default=1)
