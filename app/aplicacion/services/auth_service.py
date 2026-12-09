from app.dominio.entities.rol import Rol
from app.dominio.entities.usuario import Usuario
from app.dominio.exceptions import CorreoDuplicadoError, CredencialesInvalidasError
from app.infraestructura.security import hashear_contrasena, verificar_contrasena
from app.persistencia.repositories.usuario_repository import UsuarioRepository


class AuthService:
    def __init__(self, repositorio: UsuarioRepository):
        self.repositorio = repositorio

    def registrar(
        self,
        nombre: str,
        correo: str,
        contrasena: str,
        rol: Rol = Rol.EMPLEADO,
    ) -> Usuario:
        correo_normalizado = correo.strip().lower()
        if self.repositorio.obtener_por_correo(correo_normalizado):
            raise CorreoDuplicadoError("El correo ya está registrado")

        usuario = Usuario(
            id=None,
            nombre=nombre.strip(),
            correo=correo_normalizado,
            contrasena_hash=hashear_contrasena(contrasena),
            rol=rol,
            activo=True,
        )
        return self.repositorio.crear(usuario)

    def autenticar(self, correo: str, contrasena: str) -> Usuario:
        usuario = self.repositorio.obtener_por_correo(correo.strip().lower())
        if not usuario or not verificar_contrasena(contrasena, usuario.contrasena_hash):
            raise CredencialesInvalidasError("Correo o contraseña incorrectos")
        if not usuario.activo:
            raise CredencialesInvalidasError("El usuario está inactivo")
        return usuario
