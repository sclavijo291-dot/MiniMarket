"""Carga datos semilla para la sustentación (idempotente).

Uso:  python seed.py
Crea un usuario ADMIN y uno EMPLEADO si aún no existen.
"""

from app.aplicacion.services.auth_service import AuthService
from app.dominio.entities.rol import Rol
from app.infraestructura.database import Base, SessionLocal, engine
from app.persistencia.models import producto_model, usuario_model  # noqa: F401
from app.persistencia.repositories.usuario_repository import UsuarioRepository

SEMILLAS = [
    ("Administrador", "admin@minimarket.com", "Admin123*", Rol.ADMIN),
    ("Empleado", "empleado@minimarket.com", "Empleado123*", Rol.EMPLEADO),
]


def sembrar() -> None:
    Base.metadata.create_all(bind=engine)
    db = SessionLocal()
    try:
        repositorio = UsuarioRepository(db)
        servicio = AuthService(repositorio)
        for nombre, correo, contrasena, rol in SEMILLAS:
            if repositorio.obtener_por_correo(correo):
                print(f"= Ya existe {rol.value}: {correo}")
                continue
            servicio.registrar(nombre, correo, contrasena, rol)
            print(f"+ Creado {rol.value}: {correo} (clave: {contrasena})")
    finally:
        db.close()


if __name__ == "__main__":
    sembrar()
