from datetime import timedelta
from decimal import Decimal

from conexionBD import conexion, cursor


class CorteCaja:
    """Corte de la jornada. Solo se guarda el efectivo contado: los totales
    (ventas, entradas, salidas y diferencia) se calculan con las ventas y los
    movimientos de caja de esa fecha."""

    def __init__(self, id_usuario, efectivo_contado):
        self._id_usuario = id_usuario
        self._efectivo_contado = efectivo_contado

    @property
    def id_usuario(self):
        return self._id_usuario

    @id_usuario.setter
    def id_usuario(self, id_usuario):
        self._id_usuario = id_usuario

    @property
    def efectivo_contado(self):
        return self._efectivo_contado

    @efectivo_contado.setter
    def efectivo_contado(self, efectivo_contado):
        self._efectivo_contado = efectivo_contado

    def insertar(self):
        """Guarda el corte de la jornada de hoy (solo puede haber uno por día)."""
        try:
            cursor.execute(
                "insert into corte_caja values (null,%s,curdate(),now(),%s)",
                (self._id_usuario, self._efectivo_contado),
            )
            conexion.commit()
            return True
        except Exception:
            conexion.rollback()
            return False

    @staticmethod
    def existe_corte(fecha):
        """Regresa True si ya se guardó el corte de esa jornada."""
        try:
            cursor.execute(
                "select id_corte from corte_caja where fecha_jornada=%s", (fecha,)
            )
            return cursor.fetchone() is not None
        except Exception:
            return False

    @staticmethod
    def calcular_periodo(fecha, tipo):
        """Primer y último día del corte: el día mismo o su semana (lunes a domingo)."""
        if tipo == "semanal":
            inicio = fecha - timedelta(days=fecha.weekday())
            return inicio, inicio + timedelta(days=6)
        return fecha, fecha

    @staticmethod
    def resumen(inicio, fin):
        """Métricas del corte entre dos fechas (incluyendo ambas)."""
        datos = {
            "numero_ventas": 0,
            "total_vendido": Decimal(0),
            "kilogramos": Decimal(0),
            "efectivo": Decimal(0),
            "tarjeta": Decimal(0),
            "transferencia": Decimal(0),
            "producto_mas_vendido": "Sin ventas",
            "entradas": Decimal(0),
            "salidas": Decimal(0),
            "mermas": Decimal(0),
        }
        periodo = (inicio, fin)
        try:
            cursor.execute(
                "select count(*), coalesce(sum(vt.total),0) from venta v "
                "join venta_total vt on vt.id_venta=v.id_venta "
                "where date(v.fecha) between %s and %s",
                periodo,
            )
            datos["numero_ventas"], datos["total_vendido"] = cursor.fetchone()

            cursor.execute(
                "select coalesce(sum(d.kilogramos),0) from detalle_venta d "
                "join venta v on v.id_venta=d.id_venta "
                "where date(v.fecha) between %s and %s",
                periodo,
            )
            datos["kilogramos"] = cursor.fetchone()[0]

            cursor.execute(
                "select f.nombre, sum(vt.total) from venta v "
                "join venta_total vt on vt.id_venta=v.id_venta "
                "join forma_pago f on f.id_forma_pago=v.id_forma_pago "
                "where date(v.fecha) between %s and %s group by f.nombre",
                periodo,
            )
            for forma_pago, total in cursor.fetchall():
                if forma_pago == "Efectivo":
                    datos["efectivo"] = total
                elif forma_pago == "Tarjeta":
                    datos["tarjeta"] = total
                else:
                    datos["transferencia"] = total

            cursor.execute(
                "select p.nombre, sum(d.kilogramos) as total_kg "
                "from detalle_venta d join venta v on v.id_venta=d.id_venta "
                "join producto p on p.id_producto=d.id_producto "
                "where date(v.fecha) between %s and %s "
                "group by p.id_producto, p.nombre order by total_kg desc limit 1",
                periodo,
            )
            registro = cursor.fetchone()
            if registro is not None:
                datos["producto_mas_vendido"] = f"{registro[0]} ({registro[1]:.3f} kg)"

            cursor.execute(
                "select t.nombre, sum(m.monto) from movimiento_caja m "
                "join tipo_movimiento t on t.id_tipo_movimiento=m.id_tipo_movimiento "
                "where date(m.fecha) between %s and %s group by t.nombre",
                periodo,
            )
            for tipo, monto in cursor.fetchall():
                if tipo == "Entrada":
                    datos["entradas"] = monto
                else:
                    datos["salidas"] = monto

            cursor.execute(
                "select coalesce(sum(kilogramos),0) from baja_producto "
                "where date(fecha) between %s and %s",
                periodo,
            )
            datos["mermas"] = cursor.fetchone()[0]
        except Exception:
            pass
        return datos

    @staticmethod
    def consultar_ventas_dia(fecha):
        """Ventas de un día: ticket, hora, kilogramos, forma de pago y total."""
        try:
            cursor.execute(
                "select v.id_venta, date_format(v.fecha,'%%H:%%i'), "
                "(select coalesce(sum(d.kilogramos),0) from detalle_venta d "
                "where d.id_venta=v.id_venta), f.nombre, vt.total "
                "from venta v join venta_total vt on vt.id_venta=v.id_venta "
                "join forma_pago f on f.id_forma_pago=v.id_forma_pago "
                "where date(v.fecha)=%s order by v.fecha",
                (fecha,),
            )
            return cursor.fetchall()
        except Exception:
            return []

    @staticmethod
    def consultar_ventas_por_dia(inicio, fin):
        """Un renglón por cada día del periodo: fecha, ventas, kilogramos y total."""
        ventas = {}
        try:
            cursor.execute(
                "select date(v.fecha), count(*), sum(vt.total) from venta v "
                "join venta_total vt on vt.id_venta=v.id_venta "
                "where date(v.fecha) between %s and %s group by date(v.fecha)",
                (inicio, fin),
            )
            for dia, cantidad, total in cursor.fetchall():
                ventas[dia] = [cantidad, Decimal(0), total]
            cursor.execute(
                "select date(v.fecha), sum(d.kilogramos) from detalle_venta d "
                "join venta v on v.id_venta=d.id_venta "
                "where date(v.fecha) between %s and %s group by date(v.fecha)",
                (inicio, fin),
            )
            for dia, kilogramos in cursor.fetchall():
                ventas[dia][1] = kilogramos
        except Exception:
            pass
        filas = []
        dia = inicio
        while dia <= fin:
            cantidad, kilogramos, total = ventas.get(dia, [0, Decimal(0), Decimal(0)])
            filas.append((dia, cantidad, kilogramos, total))
            dia += timedelta(days=1)
        return filas
