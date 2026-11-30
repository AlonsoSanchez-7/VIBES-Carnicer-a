import math

from controllers.errores import ErrorAplicacion, protegido
from models.producto import Producto
from models.venta import Venta


class VentaController:
    """Carrito de venta, cobro y ticket."""

    def __init__(self, auth):
        self._auth = auth
        self._venta = None

    def _venta_actual(self):
        self._auth.exigir_sesion()
        # Si cambió el usuario, se descarta el carrito anterior
        if self._venta is None or self._venta.usuario is not self._auth.usuario_actual:
            self._venta = Venta(usuario=self._auth.usuario_actual)
        return self._venta

    @protegido
    def productos_disponibles(self):
        """Etiquetas para el combo: solo productos con existencia."""
        self._venta_actual()
        etiquetas = []
        for fila in Producto.consultar():
            p = Producto.desde_fila(fila)
            if p.stock_kg <= 0:
                continue
            etiquetas.append(f"{p.id_producto} - {p.nombre} (${p.precio_kg:.2f}/kg | Disp: {p.stock_kg:.2f} kg)")
        return etiquetas

    @staticmethod
    def _id_desde_etiqueta(etiqueta):
        """La etiqueta empieza con 'ID - nombre'; solo el ID es confiable."""
        try:
            return int(etiqueta.split(" - ", 1)[0])
        except (ValueError, AttributeError):
            raise ErrorAplicacion("Selecciona un producto.")

    @protegido
    def agregar_item(self, etiqueta, kg_texto):
        venta = self._venta_actual()
        id_producto = self._id_desde_etiqueta(etiqueta)
        try:
            kg = float(kg_texto)
        except ValueError:
            raise ErrorAplicacion("Los kg deben ser un número.")
        if not math.isfinite(kg):
            raise ErrorAplicacion("Los kg deben ser un número válido.")
        # Se lee el producto fresco de la BD para validar contra el stock real
        filas = Producto.buscar(id_producto)
        if not filas:
            raise ErrorAplicacion("El producto ya no existe.")
        venta.agregar_item(Producto.desde_fila(filas[0]), kg)

    def quitar_item(self, indice):
        self._venta_actual().quitar_item(indice)

    def items(self):
        return [
            (p.id_producto, p.nombre, p.descripcion or "Corte", f"{kg:.2f} kg", f"${sub:.2f}")
            for p, kg, sub in self._venta_actual().items
        ]

    def total(self):
        return self._venta_actual().calcular_total()

    @protegido
    def cobrar(self):
        """Registra la venta y devuelve el texto del ticket."""
        venta = self._venta_actual()
        if not venta.items:
            raise ErrorAplicacion("Agrega al menos un producto a la venta.")
        venta.registrar_venta()
        ticket = venta.generar_recibo()
        self._venta = None
        return ticket
