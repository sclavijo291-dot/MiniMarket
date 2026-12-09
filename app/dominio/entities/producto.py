from dataclasses import dataclass
from decimal import Decimal


@dataclass
class Producto:
    id: int | None
    nombre: str
    descripcion: str | None
    precio: Decimal
    cantidad_disponible: int
    categoria: str
    activo: bool = True
