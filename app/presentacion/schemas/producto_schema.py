from decimal import Decimal
from typing import Annotated

from pydantic import BaseModel, ConfigDict, Field

PrecioPositivo = Annotated[Decimal, Field(gt=0, max_digits=10, decimal_places=2)]
CantidadNoNegativa = Annotated[int, Field(ge=0)]


class ProductoCrear(BaseModel):
    nombre: str = Field(min_length=1, max_length=150)
    descripcion: str | None = Field(default=None, max_length=500)
    precio: PrecioPositivo
    cantidad_disponible: CantidadNoNegativa
    categoria: str = Field(min_length=1, max_length=100)


class ProductoActualizar(BaseModel):
    precio: PrecioPositivo | None = None
    cantidad_disponible: CantidadNoNegativa | None = None


class ProductoPublico(BaseModel):
    id: int
    nombre: str
    descripcion: str | None
    precio: Decimal
    cantidad_disponible: int
    categoria: str
    activo: bool

    model_config = ConfigDict(from_attributes=True)
