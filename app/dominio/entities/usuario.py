from dataclasses import dataclass

from app.dominio.entities.rol import Rol


@dataclass
class Usuario:
    id: int | None
    nombre: str
    correo: str
    contrasena_hash: str
    rol: Rol
    activo: bool = True
