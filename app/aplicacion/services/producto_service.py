from decimal import Decimal

from app.dominio.entities.producto import Producto
from app.dominio.entities.rol import Rol
from app.dominio.exceptions import (
    PermisoDenegadoError,
    ProductoInvalidoError,
    ProductoNoEncontradoError,
)
from app.persistencia.repositories.producto_repository import ProductoRepository


class ProductoService:
    def __init__(self, repositorio: ProductoRepository):
        self.repositorio = repositorio

    def crear(
        self,
        nombre: str,
        descripcion: str | None,
        precio: Decimal,
        cantidad_disponible: int,
        categoria: str,
    ) -> Producto:
        self._validar(nombre, precio, cantidad_disponible, categoria)
        producto = Producto(
            id=None,
            nombre=nombre.strip(),
            descripcion=descripcion.strip() if descripcion else None,
            precio=precio,
            cantidad_disponible=cantidad_disponible,
            categoria=categoria.strip(),
            activo=True,
        )
        return self.repositorio.crear(producto)

    def listar(self, solo_activos: bool = False) -> list[Producto]:
        return self.repositorio.listar(solo_activos=solo_activos)

    def obtener(self, producto_id: int) -> Producto:
        return self._obtener_o_error(producto_id)

    def actualizar(
        self,
        producto_id: int,
        precio: Decimal | None,
        cantidad_disponible: int | None,
        rol: Rol,
    ) -> Producto:
        if rol == Rol.EMPLEADO and precio is not None:
            raise PermisoDenegadoError(
                "Un empleado solo puede actualizar existencias, no el precio"
            )
        if precio is None and cantidad_disponible is None:
            raise ProductoInvalidoError(
                "Debes enviar al menos el precio o la cantidad disponible"
            )

        producto = self._obtener_o_error(producto_id)
        nuevo_precio = precio if precio is not None else producto.precio
        nueva_cantidad = (
            cantidad_disponible
            if cantidad_disponible is not None
            else producto.cantidad_disponible
        )
        self._validar(producto.nombre, nuevo_precio, nueva_cantidad, producto.categoria)

        producto.precio = nuevo_precio
        producto.cantidad_disponible = nueva_cantidad
        return self.repositorio.actualizar(producto)

    def desactivar(self, producto_id: int) -> Producto:
        producto = self._obtener_o_error(producto_id)
        producto.activo = False
        return self.repositorio.actualizar(producto)

    def _obtener_o_error(self, producto_id: int) -> Producto:
        producto = self.repositorio.obtener_por_id(producto_id)
        if producto is None:
            raise ProductoNoEncontradoError("El producto no existe")
        return producto

    @staticmethod
    def _validar(
        nombre: str,
        precio: Decimal,
        cantidad_disponible: int,
        categoria: str,
    ) -> None:
        if not nombre or not nombre.strip():
            raise ProductoInvalidoError("El producto debe tener un nombre")
        if not categoria or not categoria.strip():
            raise ProductoInvalidoError("El producto debe tener una categoría")
        if precio <= 0:
            raise ProductoInvalidoError("El precio debe ser mayor que cero")
        if cantidad_disponible < 0:
            raise ProductoInvalidoError(
                "La cantidad disponible no puede ser negativa"
            )
