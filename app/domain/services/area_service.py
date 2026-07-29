from app.infrastructure.persistence.models.area_model import AreaModel
from app.infrastructure.persistence.models.area_producer_model import AreaProducerModel
from app.extensions import db


def get_or_create_area(name):
    name = name.lower().title()
    area = AreaModel.query.filter_by(name=name).first()

    if not area:
        area = AreaModel(name=name)
        db.session.add(area)
        db.session.commit()

    return area


def update_area_sent_info(area_id):
    area = AreaModel.query.get(area_id)
    if area:
        area.last_sent = db.func.now()
        area.total_shipments += 1
        db.session.commit()


def get_or_create_area_producer(area_info, area_id):
    name = area_info.name.title()
    # del excel viene como float o int, por eso se hace el cast a str
    clave = str(area_info.clave)

    # validaciones
    if len(clave) > 10:
        clave = 'NA'

    area_producer = AreaProducerModel.query.filter_by(
        name=name, area_id=area_id).first()

    if not area_producer:
        area_producer = AreaProducerModel(
            name=name, clave=clave, area_id=area_id
        )
        db.session.add(area_producer)
        db.session.commit()

    return area_producer
