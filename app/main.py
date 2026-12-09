from contextlib import asynccontextmanager

from fastapi import FastAPI

from app.infraestructura.database import Base, engine
from app.persistencia.models import (  # noqa: F401  (registra las tablas)
    producto_model,
    usuario_model,
)
from app.presentacion.routers import auth_router, productos_router, usuarios_router


@asynccontextmanager
async def lifespan(app: FastAPI):
    Base.metadata.create_all(bind=engine)
    yield


app = FastAPI(
    title="MiniMarket API",
    description="Gestión de productos, inventario y usuarios para un minimarket.",
    version="0.3.0",
    lifespan=lifespan,
)

app.include_router(auth_router.router)
app.include_router(usuarios_router.router)
app.include_router(productos_router.router)


@app.get("/", tags=["Salud"], summary="Verificar que la API está en línea")
def estado():
    return {"estado": "ok", "servicio": "MiniMarket API"}
