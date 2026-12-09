from sqlalchemy import Boolean, Column, Integer, Numeric, String

from app.infraestructura.database import Base


class ProductoModel(Base):
    __tablename__ = "productos"

    id = Column(Integer, primary_key=True, autoincrement=True)
    nombre = Column(String(150), nullable=False)
    descripcion = Column(String(500), nullable=True)
    precio = Column(Numeric(10, 2), nullable=False)
    cantidad_disponible = Column(Integer, nullable=False, default=0)
    categoria = Column(String(100), nullable=False)
    activo = Column(Boolean, nullable=False, default=True)
