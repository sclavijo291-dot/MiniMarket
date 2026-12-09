from sqlalchemy.orm import Session

from app.dominio.entities.rol import Rol
from app.dominio.entities.usuario import Usuario
from app.persistencia.models.usuario_model import UsuarioModel


class UsuarioRepository:
    def __init__(self, db: Session):
        self.db = db

    def obtener_por_correo(self, correo: str) -> Usuario | None:
        modelo = (
            self.db.query(UsuarioModel)
            .filter(UsuarioModel.correo == correo)
            .first()
        )
        return self._a_entidad(modelo) if modelo else None

    def obtener_por_id(self, usuario_id: int) -> Usuario | None:
        modelo = self.db.get(UsuarioModel, usuario_id)
        return self._a_entidad(modelo) if modelo else None

    def contar(self) -> int:
        return self.db.query(UsuarioModel).count()

    def crear(self, usuario: Usuario) -> Usuario:
        modelo = UsuarioModel(
            nombre=usuario.nombre,
            correo=usuario.correo,
            contrasena_hash=usuario.contrasena_hash,
            rol=usuario.rol,
            activo=usuario.activo,
        )
        self.db.add(modelo)
        self.db.commit()
        self.db.refresh(modelo)
        return self._a_entidad(modelo)

    @staticmethod
    def _a_entidad(modelo: UsuarioModel) -> Usuario:
        return Usuario(
            id=modelo.id,
            nombre=modelo.nombre,
            correo=modelo.correo,
            contrasena_hash=modelo.contrasena_hash,
            rol=Rol(modelo.rol),
            activo=modelo.activo,
        )
