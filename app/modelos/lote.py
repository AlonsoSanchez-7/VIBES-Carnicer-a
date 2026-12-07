from decimal import Decimal

from conexionBD import cursor

DIAS_AVISO_CADUCIDAD = 2


class Lote:
    """Un lote es una entrada de mercancía con su fecha de caducidad.

    Los métodos que modifican datos NO hacen commit: quien los llama
    (Producto, Venta, BajaProducto) confirma toda la operación junta.
    """

    def __init__(self, id_producto, cantidad, fecha_caducidad):
        self._id_producto = id_producto
        self._cantidad = cantidad
        self._fecha_caducidad = fecha_caducidad

    @property
    def id_producto(self):
        return self._id_producto

    @id_producto.setter
    def id_producto(self, id_producto):
        self._id_producto = id_producto

    @property
    def cantidad(self):
        return self._cantidad

    @cantidad.setter
    def cantidad(self, cantidad):
        self._cantidad = cantidad

    @property
    def fecha_caducidad(self):
        return self._fecha_caducidad

    @fecha_caducidad.setter
    def fecha_caducidad(self, fecha_caducidad):
        self._fecha_caducidad = fecha_caducidad

    def insertar(self):
        cursor.execute(
            "insert into lote values (null,%s,%s,%s,curdate(),%s)",
            (self._id_producto, self._cantidad, self._cantidad, self._fecha_caducidad),
        )

    @staticmethod
    def descontar(id_producto, kilogramos, solo_vigentes):
        """Descuenta kilogramos empezando por el lote que caduca primero."""
        consulta = (
            "select id_lote, cantidad_disponible from lote "
            "where id_producto=%s and cantidad_disponible>0"
        )
        if solo_vigentes:
            consulta += " and fecha_caducidad>=curdate()"
        cursor.execute(consulta + " order by fecha_caducidad", (id_producto,))
        pendiente = Decimal(kilogramos)
        for id_lote, disponible in cursor.fetchall():
            if pendiente <= 0:
                break
            quitar = min(disponible, pendiente)
            cursor.execute(
                "update lote set cantidad_disponible=cantidad_disponible-%s "
                "where id_lote=%s",
                (quitar, id_lote),
            )
            pendiente -= quitar
        return pendiente <= 0

    @staticmethod
    def cantidad_vendible(id_producto):
        """Kilogramos que se pueden vender (sin contar los lotes caducados)."""
        try:
            cursor.execute(
                "select coalesce(sum(cantidad_disponible),0) from lote "
                "where id_producto=%s and fecha_caducidad>=curdate()",
                (id_producto,),
            )
            return cursor.fetchone()[0]
        except Exception:
            return Decimal(0)

    @staticmethod
    def cambiar_fecha_proxima(id_producto, fecha_caducidad):
        """Cambia la fecha del lote que caduca primero."""
        cursor.execute(
            "select id_lote from lote where id_producto=%s and "
            "cantidad_disponible>0 order by fecha_caducidad limit 1",
            (id_producto,),
        )
        registro = cursor.fetchone()
        if registro is not None:
            cursor.execute(
                "update lote set fecha_caducidad=%s where id_lote=%s",
                (fecha_caducidad, registro[0]),
            )

    @staticmethod
    def consultar_alertas():
        """Lotes caducados o por caducar: (producto, kg, fecha, días que faltan).

        Los días son negativos cuando el lote ya caducó.
        """
        try:
            cursor.execute(
                "select p.nombre, l.cantidad_disponible, l.fecha_caducidad, "
                "datediff(l.fecha_caducidad, curdate()) "
                "from lote l join producto p on p.id_producto=l.id_producto "
                "where p.activo=1 and l.cantidad_disponible>0 and "
                "l.fecha_caducidad<=date_add(curdate(), interval %s day) "
                "order by l.fecha_caducidad",
                (DIAS_AVISO_CADUCIDAD,),
            )
            return cursor.fetchall()
        except Exception:
            return []
