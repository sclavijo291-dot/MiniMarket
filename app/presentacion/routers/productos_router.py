from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from app.aplicacion.services.producto_service import ProductoService
from app.dominio.entities.rol import Rol
from app.dominio.entities.usuario import Usuario
from app.dominio.exceptions import (
    PermisoDenegadoError,
    ProductoInvalidoError,
    ProductoNoEncontradoError,
)
from app.persistencia.repositories.producto_repository import ProductoRepository
from app.presentacion.dependencies import (
    get_current_user,
    get_db,
    require_role,
)
from app.presentacion.schemas.producto_schema import (
    ProductoActualizar,
    ProductoCrear,
    ProductoPublico,
)

router = APIRouter(prefix="/productos", tags=["Productos"])


@router.post(
    "",
    response_model=ProductoPublico,
    status_code=status.HTTP_201_CREATED,
    summary="Registrar un producto (solo ADMIN)",
)
def crear_producto(
    datos: ProductoCrear,
    _admin: Usuario = Depends(require_role(Rol.ADMIN)),
    db: Session = Depends(get_db),
):
    servicio = ProductoService(ProductoRepository(db))
    try:
        return servicio.crear(
            datos.nombre,
            datos.descripcion,
            datos.precio,
            datos.cantidad_disponible,
            datos.categoria,
        )
    except ProductoInvalidoError as error:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST, detail=str(error)
        )


@router.get(
    "",
    response_model=list[ProductoPublico],
    summary="Consultar todos los productos",
)
def listar_productos(
    solo_activos: bool = False,
    _usuario: Usuario = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    servicio = ProductoService(ProductoRepository(db))
    return servicio.listar(solo_activos=solo_activos)


@router.get(
    "/{producto_id}",
    response_model=ProductoPublico,
    summary="Consultar un producto por su identificador",
)
def obtener_producto(
    producto_id: int,
    _usuario: Usuario = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    servicio = ProductoService(ProductoRepository(db))
    try:
        return servicio.obtener(producto_id)
    except ProductoNoEncontradoError as error:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND, detail=str(error)
        )


@router.patch(
    "/{producto_id}",
    response_model=ProductoPublico,
    summary="Actualizar precio (ADMIN) y/o cantidad disponible (ADMIN y EMPLEADO)",
)
def actualizar_producto(
    producto_id: int,
    datos: ProductoActualizar,
    usuario: Usuario = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    servicio = ProductoService(ProductoRepository(db))
    try:
        return servicio.actualizar(
            producto_id, datos.precio, datos.cantidad_disponible, usuario.rol
        )
    except ProductoNoEncontradoError as error:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND, detail=str(error)
        )
    except PermisoDenegadoError as error:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN, detail=str(error)
        )
    except ProductoInvalidoError as error:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST, detail=str(error)
        )


@router.delete(
    "/{producto_id}",
    response_model=ProductoPublico,
    summary="Desactivar un producto (solo ADMIN)",
)
def desactivar_producto(
    producto_id: int,
    _admin: Usuario = Depends(require_role(Rol.ADMIN)),
    db: Session = Depends(get_db),
):
    servicio = ProductoService(ProductoRepository(db))
    try:
        return servicio.desactivar(producto_id)
    except ProductoNoEncontradoError as error:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND, detail=str(error)
        )
