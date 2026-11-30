"""Error único que los controladores muestran a las vistas."""
import logging
from functools import wraps

from models.conexion import ErrorBD, ErrorIntegridad

log = logging.getLogger("carniceria")


class ErrorAplicacion(Exception):
    """Mensaje listo para mostrarse al usuario."""


def protegido(f):
    """Convierte errores de validación y de BD en ErrorAplicacion."""
    @wraps(f)
    def envoltura(*args, **kwargs):
        try:
            return f(*args, **kwargs)
        except ErrorAplicacion:
            raise
        except ValueError as e:
            raise ErrorAplicacion(str(e)) from e
        except ErrorIntegridad as e:
            log.error("Integridad: %s", e)
            raise ErrorAplicacion("La operación viola una restricción de la base de datos.") from e
        except ErrorBD as e:
            log.error("BD: %s", e)
            raise ErrorAplicacion("No fue posible comunicarse con la base de datos. Inténtalo más tarde.") from e
    return envoltura
