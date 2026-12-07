from conexionBD import conexion, cursor


class MovimientoCaja:
    """Dinero que entra o sale de la caja sin ser una venta (fondo, gastos, retiros)."""

    def __init__(self, id_usuario, tipo, concepto, monto):
        self._id_usuario = id_usuario
        self._tipo = tipo
        self._concepto = concepto
        self._monto = monto

    @property
    def id_usuario(self):
        return self._id_usuario

    @id_usuario.setter
    def id_usuario(self, id_usuario):
        self._id_usuario = id_usuario

    @property
    def tipo(self):
        return self._tipo

    @tipo.setter
    def tipo(self, tipo):
        self._tipo = tipo

    @property
    def concepto(self):
        return self._concepto

    @concepto.setter
    def concepto(self, concepto):
        self._concepto = concepto

    @property
    def monto(self):
        return self._monto

    @monto.setter
    def monto(self, monto):
        self._monto = monto

    def insertar(self):
        try:
            cursor.execute(
                "insert into movimiento_caja values (null,%s,"
                "(select id_tipo_movimiento from tipo_movimiento where nombre=%s),"
                "%s,%s,now())",
                (self._id_usuario, self._tipo, self._concepto, self._monto),
            )
            conexion.commit()
            return True
        except Exception:
            conexion.rollback()
            return False
