from datetime import datetime, date

from models.conexion import transaccion, consultar


class Venta:
    def __init__(self, usuario, cliente=None, id_venta=None, fecha=None):
        self._id_venta = id_venta
        self._fecha = fecha if fecha else datetime.now()
        self._total = 0.0
        self._items = []  # lista de (Producto, kg, subtotal)
        self._usuario = usuario
        self._cliente = cliente

    @property
    def id_venta(self):
        return self._id_venta

    @property
    def fecha(self):
        return self._fecha

    @property
    def total(self):
        return self._total

    @property
    def items(self):
        return self._items

    @property
    def usuario(self):
        return self._usuario

    @property
    def cliente(self):
        return self._cliente

    @cliente.setter
    def cliente(self, valor):
        self._cliente = valor

    def agregar_item(self, producto, kg):
        if kg <= 0:
            raise ValueError("El peso debe ser mayor a 0 kg.")
        kg_en_carrito = sum(k for p, k, _ in self._items if p.id_producto == producto.id_producto)
        if (kg + kg_en_carrito) > producto.stock_kg:
            raise ValueError(
                f"Stock insuficiente de {producto.nombre}. Disponible: {producto.stock_kg:.2f} kg."
            )
        subtotal = round(producto.precio_kg * kg, 2)
        self._items.append((producto, kg, subtotal))
        self.calcular_total()

    def quitar_item(self, indice):
        if 0 <= indice < len(self._items):
            del self._items[indice]
            self.calcular_total()

    def limpiar_items(self):
        self._items.clear()
        self._total = 0.0

    def calcular_total(self):
        self._total = round(sum(sub for _, _, sub in self._items), 2)
        return self._total

    def registrar_venta(self):
        """Guarda la venta de forma atómica; descuenta stock verificando existencias reales."""
        if not self._items:
            raise ValueError("La venta no tiene productos.")
        fecha = datetime.now()
        self.calcular_total()
        id_cli = self._cliente.id_cliente if self._cliente else None

        with transaccion() as cur:
            cur.execute(
                "INSERT INTO venta (fecha, total, id_cliente, id_usuario) VALUES (%s, %s, %s, %s)",
                (fecha.strftime("%Y-%m-%d %H:%M:%S"), self._total, id_cli, self._usuario.id_usuario),
            )
            id_venta = cur.lastrowid
            for prod, kg, subtotal in self._items:
                # La condición stock_kg >= kg evita vender más de lo que hay realmente
                cur.execute(
                    "UPDATE producto SET stock_kg = stock_kg - %s WHERE id_producto = %s AND stock_kg >= %s",
                    (kg, prod.id_producto, kg),
                )
                if cur.rowcount == 0:
                    raise ValueError(f"Stock insuficiente de {prod.nombre}. Actualiza la venta.")
                cur.execute(
                    """INSERT INTO detalle_venta (id_venta, id_producto, cantidad_kg, precio_kg, subtotal)
                    VALUES (%s, %s, %s, %s, %s)""",
                    (id_venta, prod.id_producto, kg, prod.precio_kg, subtotal),
                )
        self._id_venta = id_venta
        self._fecha = fecha
        return True

    def generar_recibo(self):
        lineas = [
            "====================================",
            "          CARNICERÍA S.G.           ",
            " Con el producto y atención que ud. ",
            "              merece                ",
            "====================================",
            f"Ticket No. : {self._id_venta}",
            f"Fecha      : {self._fecha.strftime('%d/%m/%Y %H:%M')}",
            f"Atendió    : {self._usuario.nombre}",
        ]
        if self._cliente:
            lineas.append(f"Cliente    : {self._cliente.nombre}")
        lineas.append("------------------------------------")
        for prod, kg, subtotal in self._items:
            lineas.append(f"{prod.nombre}")
            lineas.append(f"  {kg:.3f} kg x ${prod.precio_kg:.2f} = ${subtotal:.2f}")
        lineas.append("------------------------------------")
        lineas.append(f"TOTAL A PAGAR: ${self._total:.2f} MXN")
        lineas.append("====================================")
        return "\n".join(lineas)

    @staticmethod
    def generar_corte(fecha_str=None):
        if not fecha_str:
            fecha_str = date.today().strftime("%Y-%m-%d")
        ventas = consultar(
            """SELECT v.id_venta, v.fecha, u.nombre, IFNULL(c.nombre, 'Público General'), v.total
            FROM venta v
            JOIN usuario u ON v.id_usuario = u.id_usuario
            LEFT JOIN cliente c ON v.id_cliente = c.id_cliente
            WHERE DATE(v.fecha) = %s
            ORDER BY v.fecha DESC""",
            (fecha_str,),
        )
        return ventas, round(sum(v[4] for v in ventas), 2)

    @staticmethod
    def resumen_dia(fecha_str):
        """(numero_de_ventas, kg_vendidos, ingresos) de una fecha AAAA-MM-DD."""
        n, total = consultar(
            "SELECT COUNT(*), IFNULL(SUM(total), 0) FROM venta WHERE DATE(fecha) = %s", (fecha_str,)
        )[0]
        kg = consultar(
            """SELECT IFNULL(SUM(d.cantidad_kg), 0) FROM detalle_venta d
            JOIN venta v ON v.id_venta = d.id_venta WHERE DATE(v.fecha) = %s""",
            (fecha_str,),
        )[0][0]
        return int(n), float(kg), round(float(total), 2)
