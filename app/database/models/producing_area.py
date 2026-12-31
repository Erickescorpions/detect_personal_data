
from app.database.extensions import db


class ProducingAreaModel(db.Model):
    __tablename__ = "areas_producers"

    id = db.Column(
        db.Integer,
        primary_key=True,
        autoincrement=True,
    )

    area_id = db.Column(
        db.Integer,
        db.ForeignKey("areas.id"),
        nullable=True,
    )

    name = db.Column(
        db.String(128),
        nullable=True,
    )

    area = db.relationship(
        "AreaModel",
        back_populates="producers",
    )

    __table_args__ = (
        db.UniqueConstraint(
            "area_id",
            "name",
            name="uq_area_producer_name",
        ),
        db.Index(
            "idx_areas_producers_area_id",
            "area_id",
        ),
    )
