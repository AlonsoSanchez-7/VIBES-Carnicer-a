from conexionBD import conexion, cursor
from modelos.lote import Lote


class BajaProducto:
    """Merma: kilogramos de un producto que se pierden (caducidad, golpes, etc.)."""

    def __init__(self, id_producto, id_usuario, kilogramos, motivo):
        self._id_producto = id_producto
        self._id_usuario = id_usuario
        self._kilogramos = kilogramos
        self._motivo = motivo

    @property
    def id_producto(self):
        return self._id_producto

    @id_producto.setter
    def id_producto(self, id_producto):
        self._id_producto = id_producto

    @property
    def id_usuario(self):
        return self._id_usuario

    @id_usuario.setter
    def id_usuario(self, id_usuario):
        self._id_usuario = id_usuario

    @property
    def kilogramos(self):
        return self._kilogramos

    @kilogramos.setter
    def kilogramos(self, kilogramos):
        self._kilogramos = kilogramos

    @property
    def motivo(self):
        return self._motivo

    @motivo.setter
    def motivo(self, motivo):
        self._motivo = motivo

    def insertar(self):
        try:
            cursor.execute(
                "select stock from existencia where id_producto=%s",
                (self._id_producto,),
            )
            if self._kilogramos > cursor.fetchone()[0]:
                return False
            cursor.execute(
                "insert into baja_producto values (null,%s,%s,%s,%s,now())",
                (self._id_producto, self._id_usuario, self._kilogramos, self._motivo),
            )
            Lote.descontar(self._id_producto, self._kilogramos, False)
            conexion.commit()
            return True
        except Exception:
            conexion.rollback()
            return False
