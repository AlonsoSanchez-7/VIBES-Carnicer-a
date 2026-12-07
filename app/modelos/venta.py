from decimal import Decimal

from conexionBD import conexion, cursor
from modelos.lote import Lote


class Venta:
    def __init__(self, id_usuario, forma_pago):
        self._id_usuario = id_usuario
        self._forma_pago = forma_pago

    @property
    def id_usuario(self):
        return self._id_usuario

    @id_usuario.setter
    def id_usuario(self, id_usuario):
        self._id_usuario = id_usuario

    @property
    def forma_pago(self):
        return self._forma_pago

    @forma_pago.setter
    def forma_pago(self, forma_pago):
        self._forma_pago = forma_pago

    @staticmethod
    def calcular_total(detalles):
        """Suma los importes de todos los renglones de la venta."""
        total = Decimal(0)
        for detalle in detalles:
            total += detalle.calcular_importe()
        return total

    def registrar(self, detalles):
        """Guarda la venta y sus renglones, y descuenta el inventario.

        Regresa el id de la venta, o 0 si algo falla (no se guarda nada).
        """
        try:
            cursor.execute(
                "insert into venta values (null,%s,now(),"
                "(select id_forma_pago from forma_pago where nombre=%s))",
                (self._id_usuario, self._forma_pago),
            )
            id_venta = cursor.lastrowid
            for detalle in detalles:
                cursor.execute(
                    "insert into detalle_venta values (null,%s,%s,%s,%s)",
                    (
                        id_venta,
                        detalle.id_producto,
                        detalle.kilogramos,
                        detalle.precio_kg,
                    ),
                )
                if not Lote.descontar(detalle.id_producto, detalle.kilogramos, True):
                    raise ValueError("Inventario insuficiente")
            conexion.commit()
            return id_venta
        except Exception:
            conexion.rollback()
            return 0

    @staticmethod
    def consultar_ticket(id_venta):
        """Datos del ticket: número (id de la venta), fecha, total, pago y cajero."""
        try:
            cursor.execute(
                "select v.id_venta, v.fecha, vt.total, f.nombre, u.nombre_usuario "
                "from venta v "
                "join venta_total vt on vt.id_venta=v.id_venta "
                "join forma_pago f on f.id_forma_pago=v.id_forma_pago "
                "join usuario u on u.id_usuario=v.id_usuario "
                "where v.id_venta=%s",
                (id_venta,),
            )
            return cursor.fetchall()
        except Exception:
            return []
