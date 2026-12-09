from decimal import Decimal

from sqlalchemy.orm import Session

from app.dominio.entities.producto import Producto
from app.persistencia.models.producto_model import ProductoModel


class ProductoRepository:
    def __init__(self, db: Session):
        self.db = db

    def crear(self, producto: Producto) -> Producto:
        modelo = ProductoModel(
            nombre=producto.nombre,
            descripcion=producto.descripcion,
            precio=producto.precio,
            cantidad_disponible=producto.cantidad_disponible,
            categoria=producto.categoria,
            activo=producto.activo,
        )
        self.db.add(modelo)
        self.db.commit()
        self.db.refresh(modelo)
        return self._a_entidad(modelo)

    def obtener_por_id(self, producto_id: int) -> Producto | None:
        modelo = self.db.get(ProductoModel, producto_id)
        return self._a_entidad(modelo) if modelo else None

    def listar(self, solo_activos: bool = False) -> list[Producto]:
        consulta = self.db.query(ProductoModel)
        if solo_activos:
            consulta = consulta.filter(ProductoModel.activo.is_(True))
        return [self._a_entidad(modelo) for modelo in consulta.all()]

    def actualizar(self, producto: Producto) -> Producto:
        modelo = self.db.get(ProductoModel, producto.id)
        modelo.nombre = producto.nombre
        modelo.descripcion = producto.descripcion
        modelo.precio = producto.precio
        modelo.cantidad_disponible = producto.cantidad_disponible
        modelo.categoria = producto.categoria
        modelo.activo = producto.activo
        self.db.commit()
        self.db.refresh(modelo)
        return self._a_entidad(modelo)

    @staticmethod
    def _a_entidad(modelo: ProductoModel) -> Producto:
        return Producto(
            id=modelo.id,
            nombre=modelo.nombre,
            descripcion=modelo.descripcion,
            precio=Decimal(str(modelo.precio)),
            cantidad_disponible=modelo.cantidad_disponible,
            categoria=modelo.categoria,
            activo=modelo.activo,
        )
