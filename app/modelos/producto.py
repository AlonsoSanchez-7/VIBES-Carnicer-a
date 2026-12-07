from conexionBD import conexion, cursor
from modelos.lote import Lote


class Producto:
    def __init__(self, nombre, cantidad, precio_kg, stock_minimo, descripcion):
        self._nombre = nombre
        self._cantidad = cantidad
        self._precio_kg = precio_kg
        self._stock_minimo = stock_minimo
        self._descripcion = descripcion

    @property
    def nombre(self):
        return self._nombre

    @nombre.setter
    def nombre(self, nombre):
        self._nombre = nombre

    @property
    def cantidad(self):
        return self._cantidad

    @cantidad.setter
    def cantidad(self, cantidad):
        self._cantidad = cantidad

    @property
    def precio_kg(self):
        return self._precio_kg

    @precio_kg.setter
    def precio_kg(self, precio_kg):
        self._precio_kg = precio_kg

    @property
    def stock_minimo(self):
        return self._stock_minimo

    @stock_minimo.setter
    def stock_minimo(self, stock_minimo):
        self._stock_minimo = stock_minimo

    @property
    def descripcion(self):
        return self._descripcion

    @descripcion.setter
    def descripcion(self, descripcion):
        self._descripcion = descripcion

    @staticmethod
    def generar_codigo():
        """Crea el siguiente código de producto: P0001, P0002, ..."""
        cursor.execute("select coalesce(max(id_producto),0)+1 from producto")
        return "P" + str(cursor.fetchone()[0]).zfill(4)

    def insertar(self, fecha_caducidad):
        """Registra el producto nuevo junto con su primer lote."""
        try:
            cursor.execute(
                "insert into producto (codigo, nombre, descripcion, precio_kg, "
                "stock_minimo) values (%s,%s,%s,%s,%s)",
                (
                    Producto.generar_codigo(),
                    self._nombre,
                    self._descripcion,
                    self._precio_kg,
                    self._stock_minimo,
                ),
            )
            Lote(cursor.lastrowid, self._cantidad, fecha_caducidad).insertar()
            conexion.commit()
            return True
        except Exception:
            conexion.rollback()
            return False

    def agregar_entrada(self, id_producto, fecha_caducidad):
        """Entrada de inventario para un producto que ya existe."""
        try:
            cursor.execute(
                "update producto set precio_kg=%s, activo=1 where id_producto=%s",
                (self._precio_kg, id_producto),
            )
            Lote(id_producto, self._cantidad, fecha_caducidad).insertar()
            conexion.commit()
            return True
        except Exception:
            conexion.rollback()
            return False

    def actualizar(self, id_producto, fecha_caducidad):
        """Modifica el producto.

        Si el stock sube, se crea un lote nuevo con la diferencia y la fecha dada.
        Si el stock baja, se descuenta empezando por el lote que caduca primero.
        Si el stock no cambia, la fecha dada es la del lote que caduca primero.
        """
        try:
            cursor.execute(
                "select stock from existencia where id_producto=%s", (id_producto,)
            )
            stock_actual = cursor.fetchone()[0]
            cursor.execute(
                "update producto set nombre=%s, descripcion=%s, precio_kg=%s, "
                "stock_minimo=%s where id_producto=%s",
                (
                    self._nombre,
                    self._descripcion,
                    self._precio_kg,
                    self._stock_minimo,
                    id_producto,
                ),
            )
            diferencia = self._cantidad - stock_actual
            if diferencia > 0:
                Lote(id_producto, diferencia, fecha_caducidad).insertar()
            elif diferencia < 0:
                Lote.descontar(id_producto, -diferencia, False)
            elif fecha_caducidad is not None:
                Lote.cambiar_fecha_proxima(id_producto, fecha_caducidad)
            conexion.commit()
            return True
        except Exception:
            conexion.rollback()
            return False

    @staticmethod
    def consultar():
        """Todos los productos: id, código, nombre, descripción, precio y stock."""
        try:
            cursor.execute(
                "select p.id_producto, p.codigo, p.nombre, p.descripcion, "
                "p.precio_kg, e.stock from producto p "
                "join existencia e on e.id_producto=p.id_producto "
                "order by p.nombre"
            )
            return cursor.fetchall()
        except Exception:
            return []

    @staticmethod
    def consultar_para_venta():
        """Productos con los kg que se pueden vender (sin lotes caducados).

        Regresa: id, código, nombre, descripción, precio y kg disponibles.
        """
        try:
            cursor.execute(
                "select p.id_producto, p.codigo, p.nombre, p.descripcion, "
                "p.precio_kg, coalesce(sum(l.cantidad_disponible),0) "
                "from producto p left join lote l on l.id_producto=p.id_producto "
                "and l.fecha_caducidad>=curdate() where p.activo=1 "
                "group by p.id_producto, p.codigo, p.nombre, p.descripcion, "
                "p.precio_kg order by p.nombre"
            )
            return cursor.fetchall()
        except Exception:
            return []

    @staticmethod
    def consultar_con_caducidad(texto=""):
        """Productos con la fecha de caducidad del lote que caduca primero."""
        try:
            cursor.execute(
                "select p.id_producto, p.nombre, e.stock, p.precio_kg, "
                "(select min(l.fecha_caducidad) from lote l "
                "where l.id_producto=p.id_producto and l.cantidad_disponible>0) "
                "from producto p join existencia e on e.id_producto=p.id_producto "
                "where p.activo=1 and (p.nombre like %s or p.codigo like %s) "
                "order by p.nombre",
                ("%" + texto + "%", "%" + texto + "%"),
            )
            return cursor.fetchall()
        except Exception:
            return []

    @staticmethod
    def buscar(id_producto):
        """Un producto: id, nombre, stock, precio, mínimo, descripción, caducidad."""
        try:
            cursor.execute(
                "select p.id_producto, p.nombre, e.stock, p.precio_kg, "
                "p.stock_minimo, p.descripcion, "
                "(select min(l.fecha_caducidad) from lote l "
                "where l.id_producto=p.id_producto and l.cantidad_disponible>0) "
                "from producto p join existencia e on e.id_producto=p.id_producto "
                "where p.id_producto=%s",
                (id_producto,),
            )
            return cursor.fetchall()
        except Exception:
            return []

    @staticmethod
    def buscar_por_nombre(nombre):
        try:
            cursor.execute(
                "select id_producto, activo from producto where nombre=%s", (nombre,)
            )
            return cursor.fetchall()
        except Exception:
            return []

    @staticmethod
    def tiene_ventas(id_producto):
        """Regresa True si el producto ya aparece en alguna venta."""
        try:
            cursor.execute(
                "select count(*) from detalle_venta where id_producto=%s",
                (id_producto,),
            )
            return cursor.fetchone()[0] > 0
        except Exception:
            return True

    @staticmethod
    def desactivar(id_producto, id_usuario):
        """Quita el producto de las listas sin borrar su historial de ventas.

        Si le quedan kilogramos, se registran como merma.
        """
        try:
            cursor.execute(
                "select stock from existencia where id_producto=%s", (id_producto,)
            )
            stock = cursor.fetchone()[0]
            if stock > 0:
                cursor.execute(
                    "insert into baja_producto values (null,%s,%s,%s,%s,now())",
                    (id_producto, id_usuario, stock, "Producto eliminado del sistema"),
                )
                Lote.descontar(id_producto, stock, False)
            cursor.execute(
                "update producto set activo=0 where id_producto=%s", (id_producto,)
            )
            conexion.commit()
            return True
        except Exception:
            conexion.rollback()
            return False

    @staticmethod
    def eliminar(id_producto):
        """Borra el producto junto con sus lotes y sus mermas."""
        try:
            cursor.execute(
                "delete from baja_producto where id_producto=%s", (id_producto,)
            )
            cursor.execute("delete from lote where id_producto=%s", (id_producto,))
            cursor.execute("delete from producto where id_producto=%s", (id_producto,))
            conexion.commit()
            return True
        except Exception:
            conexion.rollback()
            return False

    @staticmethod
    def consultar_stock_bajo():
        """Productos con stock igual o menor al stock mínimo."""
        try:
            cursor.execute(
                "select p.nombre, e.stock, p.stock_minimo from producto p "
                "join existencia e on e.id_producto=p.id_producto "
                "where p.activo=1 and e.stock<=p.stock_minimo order by p.nombre"
            )
            return cursor.fetchall()
        except Exception:
            return []
