# MiniMarket API

Sistema de gestión de productos e inventario para un minimarket. Incluye
autenticación con JWT y control de acceso por roles (`ADMIN` y `EMPLEADO`).

## Tecnologías

- **Python 3.14** + **FastAPI** (documentación Swagger automática en `/docs`)
- **MySQL** + **SQLAlchemy** (ORM) y **PyMySQL** (driver)
- **JWT** (PyJWT) para autenticación y **bcrypt** para hashes de contraseña

## Arquitectura por capas (5)

```
app/
├─ presentacion/    # HTTP: routers, schemas (DTOs) y dependencias
├─ aplicacion/      # Casos de uso / servicios
├─ dominio/         # Entidades y reglas de negocio puras
├─ persistencia/    # Modelos ORM y repositorios (acceso a datos)
└─ infraestructura/ # Configuración, conexión a BD y seguridad (JWT/bcrypt)
```

El flujo de una petición es:
`presentacion -> aplicacion -> dominio <- persistencia`, mientras que
`infraestructura` provee configuración, base de datos y seguridad a las demás.

## Requisitos previos

1. MySQL en ejecución.
2. Crear la base de datos y un usuario dedicado:

```sql
CREATE DATABASE IF NOT EXISTS minimarket CHARACTER SET utf8mb4;
CREATE USER IF NOT EXISTS 'minimarket'@'localhost' IDENTIFIED BY 'minimarket_dev_2026';
GRANT ALL PRIVILEGES ON minimarket.* TO 'minimarket'@'localhost';
FLUSH PRIVILEGES;
```

## Puesta en marcha

```bash
pip install -r requirements.txt
# Copiar .env.example a .env y ajustar credenciales
uvicorn app.main:app --reload
```

Swagger: <http://127.0.0.1:8000/docs>

## Endpoints implementados

| Método | Ruta                | Descripción                                   |
|--------|---------------------|-----------------------------------------------|
| GET    | `/`                 | Verificar que la API está en línea            |
| POST   | `/auth/registro`    | Registrar un usuario (contraseña hasheada)    |
| POST   | `/auth/login`       | Iniciar sesión y obtener el token JWT         |
| GET    | `/usuarios/perfil`  | Perfil del usuario autenticado (requiere JWT) |
| POST   | `/productos`        | Registrar un producto (requiere JWT)          |
| GET    | `/productos`        | Listar productos (`?solo_activos=true`)       |
| GET    | `/productos/{id}`   | Consultar un producto por id                  |
| PATCH  | `/productos/{id}`   | Actualizar precio y/o cantidad disponible     |
| DELETE | `/productos/{id}`   | Desactivar un producto (baja lógica)          |

## Avance

- [x] Estructura de 5 capas
- [x] Registro de usuarios con hash y correo único
- [x] Login y generación de token JWT
- [x] Perfil del usuario autenticado
- [x] CRUD de productos con validaciones de negocio
- [ ] Autorización por roles
- [ ] Documentación y evidencias finales
