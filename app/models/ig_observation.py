from dataclasses import dataclass
from typing import List

@dataclass
class ObservationResult:
    has_support_type: bool
    has_size_specification: bool|None
    
    @property
    def is_valid(self) -> bool:
        # Siempre debe tener tipo de soporte
        if not self.has_support_type:
            return False

        # Si no aplica tamaño (expediente abierto)
        if self.has_size_specification is None:
            return True

        # Si aplica tamaño, debe ser válido
        return self.has_size_specification