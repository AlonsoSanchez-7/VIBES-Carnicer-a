from decimal import Decimal, ROUND_HALF_UP

from conexionBD import cursor


class DetalleVenta:
    """Un renglón de la venta: un producto con sus kilogramos."""

    def __init__(self, id_producto, kilogramos, precio_kg):
        self._id_producto = id_producto
        self._kilogramos = kilogramos
        self._precio_kg = precio_kg

    @property
    def id_producto(self):
        return self._id_producto

    @id_producto.setter
    def id_producto(self, id_producto):
        self._id_producto = id_producto

    @property
    def kilogramos(self):
        return self._kilogramos

    @kilogramos.setter
    def kilogramos(self, kilogramos):
        self._kilogramos = kilogramos

    @property
    def precio_kg(self):
        return self._precio_kg

    @precio_kg.setter
    def precio_kg(self, precio_kg):
        self._precio_kg = precio_kg

    def calcular_importe(self):
        """Regla RN-01: el importe es el peso por el precio por kilogramo."""
        return DetalleVenta.importe(self._kilogramos, self._precio_kg)

    @staticmethod
    def importe(kilogramos, precio_kg):
        return (Decimal(kilogramos) * Decimal(precio_kg)).quantize(
            Decimal("0.01"), rounding=ROUND_HALF_UP
        )

    @staticmethod
    def consultar(id_venta):
        """Renglones de una venta: producto, kilogramos, precio e importe."""
        try:
            cursor.execute(
                "select p.nombre, d.kilogramos, d.precio_kg, "
                "round(d.kilogramos*d.precio_kg,2) "
                "from detalle_venta d join producto p on p.id_producto=d.id_producto "
                "where d.id_venta=%s order by d.id_detalle",
                (id_venta,),
            )
            return cursor.fetchall()
        except Exception:
            return []
