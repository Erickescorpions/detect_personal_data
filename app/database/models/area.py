from app.database.extensions import db


class AreaModel(db.Model):
    __tablename__ = "areas"

    id = db.Column(
        db.Integer,
        primary_key=True,
        autoincrement=True,
    )

    name = db.Column(
        db.String(128),
        nullable=False,
        unique=True,
    )

    last_sent = db.Column(
        db.DateTime,
        nullable=True,
    )

    total_shipments = db.Column(
        db.Integer,
        nullable=False,
        default=0,
    )

    producers = db.relationship(
        "AreaProducerModel",
        back_populates="area",
    )
