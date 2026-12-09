class ReglaNegocioError(Exception):
    """Error de una regla de negocio del dominio."""


class CorreoDuplicadoError(ReglaNegocioError):
    pass


class CredencialesInvalidasError(ReglaNegocioError):
    pass


class ProductoInvalidoError(ReglaNegocioError):
    pass


class ProductoNoEncontradoError(ReglaNegocioError):
    pass


class PermisoDenegadoError(ReglaNegocioError):
    pass
