from app.models.ig_parsing import SupportMatch
from app.utils.string_utils import normalize
import re
import unicodedata
from app.models.ig_observation import ObservationResult
from app.domain.validators.date_validator import has_valid_date

def indicate_type_support(value, supports: list[SupportMatch]):
    results = []

    for support in supports:
        if support.category == 'DIGITAL':
            is_valid = (
                'DIGITAL' in value or
                'ELECTRONICO' in value
            )

        elif support.category == 'FISICO':
            is_valid = 'FISICO' in value

        else:
            is_valid = False

        results.append(is_valid)

    return all(results)

def review_size_record(value, supports: list[SupportMatch]) -> bool:
    if not supports:
        return False

    for support in supports:
        if support.category == 'DIGITAL':
            if not re.search(r'\b(KB|MB)\b', value):
                return False

        elif support.category == 'FISICO':
            if not re.search(r'\bFOJAS?\b', value):
                return False

        else:
            return False

    return True

def observations_review(row, headers, supports: list[SupportMatch]):
    date_end_col = headers["CIERRE"] - 1
    observations_col = headers["OBSERVACIONES"] - 1

    observation_value = normalize(row.iloc[observations_col])
    has_support = indicate_type_support(observation_value, supports)

    date_end_value = row.iloc[date_end_col]

    if has_valid_date(date_end_value):
        has_size = review_size_record(observation_value, supports)
    else:
        has_size = None

    return ObservationResult(
        has_support_type=has_support,
        has_size_specification=has_size
    )