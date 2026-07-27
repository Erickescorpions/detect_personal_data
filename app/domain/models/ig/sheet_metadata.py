from dataclasses import dataclass

from app.domain.models.ig_format import IGFormat


@dataclass
class SheetMetadata:
    fondo: str = ""
    university_area: str = ""
    university_area_code: str = ""
    file_type: str = ""
    producer_area: str = ""
    producer_key: str = ""
    delivery_date: str = ""

    @property
    def is_valid(self):

        return all(
            getattr(self, field) for field in IGFormat().metadata_fields.values()
        )
