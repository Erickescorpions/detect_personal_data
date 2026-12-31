# from app.extensions import db


# class AreaProducerModel(db.Model):
#     __tablename__ = 'areas_producers'

#     id = db.Column(db.Integer, primary_key=True)
#     area_id = db.Column(db.Integer, db.ForeignKey('areas.id'), nullable=False)
#     name = db.Column(db.String(128), nullable=False)
#     clave = db.Column(db.String(10), nullable=True)
