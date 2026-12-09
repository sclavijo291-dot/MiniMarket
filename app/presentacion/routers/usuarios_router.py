from fastapi import APIRouter, Depends

from app.dominio.entities.usuario import Usuario
from app.presentacion.dependencies import get_current_user
from app.presentacion.schemas.usuario_schema import UsuarioPublico

router = APIRouter(prefix="/usuarios", tags=["Usuarios"])


@router.get(
    "/perfil",
    response_model=UsuarioPublico,
    summary="Consultar el perfil del usuario autenticado",
)
def consultar_perfil(usuario: Usuario = Depends(get_current_user)):
    return usuario
