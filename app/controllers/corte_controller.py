from datetime import date, datetime

import config
from controllers.errores import ErrorAplicacion, protegido
from models.venta import Venta


class CorteController:
    """Acceso protegido y cálculo del corte de caja."""

    def __init__(self, auth):
        self._auth = auth

    def validar_clave(self, clave):
        self._auth.exigir_sesion()
        if clave.strip() != config.CLAVE_CORTE:
            raise ErrorAplicacion("Contraseña incorrecta. Solo el dueño puede acceder al Corte.")

    @staticmethod
    def fecha_hoy():
        return date.today().strftime("%Y-%m-%d")

    @protegido
    def obtener_corte(self, fecha_texto):
        """(fecha, ventas, kg, ingresos) ya formateados para la tabla."""
        self._auth.exigir_sesion()
        fecha = fecha_texto.strip() or self.fecha_hoy()
        try:
            datetime.strptime(fecha, "%Y-%m-%d")
        except ValueError:
            raise ErrorAplicacion("La fecha debe tener el formato AAAA-MM-DD.")
        n, kg, total = Venta.resumen_dia(fecha)
        return fecha, f"{n} ventas", f"{kg:.2f} kg", f"${total:.2f}"
