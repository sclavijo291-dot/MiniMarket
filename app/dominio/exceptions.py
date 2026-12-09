class ReglaNegocioError(Exception):
    """Error de una regla de negocio del dominio."""


class CorreoDuplicadoError(ReglaNegocioError):
    pass


class CredencialesInvalidasError(ReglaNegocioError):
    pass
