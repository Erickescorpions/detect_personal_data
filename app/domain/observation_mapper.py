from .observation import Observation

def build_observations(
    row_idx: int,
    column_idx: int,
    area: str,
    violations_result: dict
) -> list[Observation]:

    observations = []

    details = violations_result.get("details", {})

    for support, violations in details.items():
        for v in violations:
            obs = Observation(
                row=row_idx + 1,
                column=column_idx,
                area=area,
                support=support,

                violation_type=v["type"],
                reason=v["reason"],
                suggestion=v["suggestion"],
                matches=v.get("match", [])
            )
            observations.append(obs)

    return observations
