from sqlalchemy import Boolean, Column, Enum, Integer, String

from app.dominio.entities.rol import Rol
from app.infraestructura.database import Base


class UsuarioModel(Base):
    __tablename__ = "usuarios"

    id = Column(Integer, primary_key=True, autoincrement=True)
    nombre = Column(String(100), nullable=False)
    correo = Column(String(150), unique=True, nullable=False, index=True)
    contrasena_hash = Column(String(255), nullable=False)
    rol = Column(Enum(Rol), nullable=False, default=Rol.EMPLEADO)
    activo = Column(Boolean, nullable=False, default=True)
