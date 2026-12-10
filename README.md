# MiniMarket API

Sistema de gestión de productos e inventario para un minimarket. Incluye
autenticación con JWT, hash de contraseñas y control de acceso por roles
(`ADMIN` y `EMPLEADO`), implementado con arquitectura de **5 capas**.

## Tecnologías

- **Python 3.14** + **FastAPI** (documentación Swagger automática en `/docs`)
- **MySQL** + **SQLAlchemy** (ORM) y **PyMySQL** (driver)
- **JWT** (PyJWT) para autenticación y **bcrypt** para el hash de contraseñas

## Arquitectura por capas (5)

```
app/
├─ presentacion/     # HTTP: routers, schemas (DTOs) y dependencias de seguridad
├─ aplicacion/       # Casos de uso / servicios (orquestan el dominio)
├─ dominio/          # Entidades y reglas de negocio puras
├─ persistencia/     # Modelos ORM y repositorios (acceso a MySQL)
└─ infraestructura/  # Configuración, conexión a BD y seguridad (JWT/bcrypt)
```

Flujo de una petición:

```
presentacion  ->  aplicacion  ->  dominio  <-  persistencia
                       ^                              ^
                       └──────── infraestructura ─────┘
                        (config, conexión, seguridad)
```

- **presentacion**: traduce HTTP a llamadas de la aplicación. Aquí se valida el
  token y el rol (`get_current_user`, `require_role`) y se serializa la salida.
- **aplicacion**: casos de uso (`AuthService`, `ProductoService`). No sabe de
  HTTP ni de SQL.
- **dominio**: entidades (`Usuario`, `Producto`, `Rol`) y errores de reglas de
  negocio. No depende de frameworks.
- **persistencia**: modelos ORM (tablas) y repositorios (consultas, mapeo
  fila ↔ entidad).
- **infraestructura**: `.env`, engine/sesión de SQLAlchemy y JWT/bcrypt.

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
# Copiar .env.example a .env y ajustar DATABASE_URL / JWT_SECRET
python seed.py            # crea los usuarios de prueba (ADMIN y EMPLEADO)
uvicorn app.main:app --reload
```

Swagger: <http://127.0.0.1:8000/docs>

### Usuarios de prueba (`seed.py`)

| Rol      | Correo                      | Contraseña    |
|----------|-----------------------------|---------------|
| ADMIN    | `admin@minimarket.com`      | `Admin123*`   |
| EMPLEADO | `empleado@minimarket.com`   | `Empleado123*`|

> El script es idempotente: si los usuarios ya existen, no hace nada.
> En una base sin usuarios, el primer registro vía API también se crea como
> `ADMIN` (bootstrap); luego solo un ADMIN autenticado puede registrar usuarios.

## Endpoints

| Método | Ruta                | Descripción                                        |
|--------|---------------------|----------------------------------------------------|
| GET    | `/`                 | Verificar que la API está en línea                 |
| POST   | `/auth/registro`    | Registrar usuario (bootstrap ADMIN / luego ADMIN)  |
| POST   | `/auth/login`       | Iniciar sesión y obtener el token JWT              |
| GET    | `/usuarios/perfil`  | Perfil del usuario autenticado (requiere JWT)      |
| POST   | `/productos`        | Registrar producto (solo ADMIN)                    |
| GET    | `/productos`        | Listar productos (`?solo_activos=true`)            |
| GET    | `/productos/{id}`   | Consultar un producto por id                       |
| PATCH  | `/productos/{id}`   | Precio (ADMIN) y/o cantidad (ADMIN/EMPLEADO)       |
| DELETE | `/productos/{id}`   | Desactivar producto (baja lógica, solo ADMIN)      |

## Roles y permisos

| Acción                            | ADMIN | EMPLEADO |
|-----------------------------------|:-----:|:--------:|
| Registrar usuarios                |  Sí   |    No    |
| Consultar productos               |  Sí   |    Sí    |
| Registrar productos               |  Sí   |    No    |
| Actualizar precio                 |  Sí   |    No    |
| Actualizar cantidad disponible    |  Sí   |    Sí    |
| Desactivar productos              |  Sí   |    No    |
| Consultar el propio perfil        |  Sí   |    Sí    |

## Cómo se registra un producto (endpoint → base de datos)

1. `POST /productos` llega a `presentacion/routers/productos_router.py`. La
   dependencia `require_role(Rol.ADMIN)` valida el JWT y que el rol sea ADMIN
   (sin token → 401; rol distinto → 403).
2. Pydantic (`ProductoCrear`) valida tipos y rangos: `precio > 0`,
   `cantidad >= 0`, `nombre` y `categoria` no vacíos (si falla → 422).
3. El router construye `ProductoService(ProductoRepository(db))` y llama a
   `crear(...)`.
4. `ProductoService` vuelve a validar las reglas de negocio en el dominio y
   arma la entidad `Producto`.
5. `ProductoRepository` crea el `ProductoModel`, hace `commit` (INSERT en MySQL)
   y devuelve la entidad.
6. El router responde `ProductoPublico` (201) sin exponer campos internos.

## Cómo JWT restringe las operaciones por rol

- En `POST /auth/login` se verifica la contraseña con `bcrypt` y se firma un
  JWT (`sub` = id, `rol`, `exp`) con `JWT_SECRET`.
- En cada endpoint protegido, `get_current_user` decodifica el token y carga el
  usuario; si el token falta, está vencido o es inválido, responde 401.
- `require_role(Rol.ADMIN)` (endpoints exclusivos) y la regla del servicio
  (EMPLEADO solo actualiza existencias) devuelven 403 cuando el rol no alcanza.

## Guion de sustentación (7 casos en Swagger)

1. **Login exitoso**: `POST /auth/login` con `admin@minimarket.com` /
   `Admin123*` → 200.
2. **Token JWT**: copiar `access_token` de la respuesta; usar **Authorize**.
3. **Endpoint protegido con token válido**: `GET /usuarios/perfil` → 200.
4. **Rechazo sin token**: quitar el token de Authorize; `GET /productos` → 401.
5. **Token inválido/expirado**: enviar un token corrupto → 401.
6. **Rol sin permisos**: login como `empleado@minimarket.com` y:
   - `POST /productos` → 403
   - `PATCH /productos/{id}` con `precio` → 403
   - `PATCH /productos/{id}` con `cantidad_disponible` → 200
7. **Perfil propio**: `GET /usuarios/perfil` con el token del empleado → 200
   con sus datos.

## Avance

- [x] Estructura de 5 capas
- [x] Registro de usuarios con hash y correo único
- [x] Login y generación de token JWT
- [x] Perfil del usuario autenticado
- [x] CRUD de productos con validaciones de negocio
- [x] Autorización por roles (ADMIN / EMPLEADO)
- [x] Datos semilla y documentación para la sustentación
