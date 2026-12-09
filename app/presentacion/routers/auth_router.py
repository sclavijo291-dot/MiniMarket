from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from app.aplicacion.services.auth_service import AuthService
from app.dominio.exceptions import CorreoDuplicadoError, CredencialesInvalidasError
from app.infraestructura.security import crear_token_acceso
from app.persistencia.repositories.usuario_repository import UsuarioRepository
from app.presentacion.dependencies import get_db
from app.presentacion.schemas.token_schema import TokenRespuesta
from app.presentacion.schemas.usuario_schema import (
    UsuarioLogin,
    UsuarioPublico,
    UsuarioRegistro,
)

router = APIRouter(prefix="/auth", tags=["Autenticación"])


@router.post(
    "/registro",
    response_model=UsuarioPublico,
    status_code=status.HTTP_201_CREATED,
    summary="Registrar un usuario del sistema",
)
def registrar_usuario(datos: UsuarioRegistro, db: Session = Depends(get_db)):
    servicio = AuthService(UsuarioRepository(db))
    try:
        return servicio.registrar(
            datos.nombre, datos.correo, datos.contrasena, datos.rol
        )
    except CorreoDuplicadoError as error:
        raise HTTPException(status_code=status.HTTP_409_CONFLICT, detail=str(error))


@router.post(
    "/login",
    response_model=TokenRespuesta,
    summary="Iniciar sesión y obtener un token JWT",
)
def iniciar_sesion(datos: UsuarioLogin, db: Session = Depends(get_db)):
    servicio = AuthService(UsuarioRepository(db))
    try:
        usuario = servicio.autenticar(datos.correo, datos.contrasena)
    except CredencialesInvalidasError as error:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED, detail=str(error)
        )

    token = crear_token_acceso(sub=str(usuario.id), rol=usuario.rol.value)
    return TokenRespuesta(access_token=token)
