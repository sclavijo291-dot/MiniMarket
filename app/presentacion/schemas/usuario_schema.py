from pydantic import BaseModel, ConfigDict, EmailStr, Field

from app.dominio.entities.rol import Rol


class UsuarioRegistro(BaseModel):
    nombre: str = Field(min_length=1, max_length=100)
    correo: EmailStr
    contrasena: str = Field(min_length=6, max_length=72)
    rol: Rol = Rol.EMPLEADO


class UsuarioLogin(BaseModel):
    correo: EmailStr
    contrasena: str


class UsuarioPublico(BaseModel):
    id: int
    nombre: str
    correo: EmailStr
    rol: Rol
    activo: bool

    model_config = ConfigDict(from_attributes=True)
