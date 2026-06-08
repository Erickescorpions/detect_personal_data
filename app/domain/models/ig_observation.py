from dataclasses import dataclass, field
from typing import List, Optional


@dataclass
class ObservationResult:
    has_support_type: bool
    has_size_specification: Optional[bool]
    has_specific_location: bool

    missing_supports: List[str] = field(default_factory=list)
    missing_sizes: List[str] = field(default_factory=list)

    @property
    def is_valid(self) -> bool:
        if not self.has_support_type:
            return False

        if self.has_size_specification is None:
            return True

        return self.has_size_specification

    @property
    def errors(self) -> List[str]:
        """
        Devuelve todos los errores en una sola lista.
        Ideal para mostrar mensajes personalizados.
        """
        return self.missing_supports + self.missing_sizes
