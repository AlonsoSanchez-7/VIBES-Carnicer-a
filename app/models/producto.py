import math
from datetime import date, datetime

import config
from models.conexion import ejecutar, consultar


def _numero(valor, campo, minimo_exclusivo=None, minimo=None):
    try:
        n = float(valor)
    except (TypeError, ValueError):
        raise ValueError(f"{campo} debe ser un número.")
    if not math.isfinite(n):
        raise ValueError(f"{campo} debe ser un número válido.")
    if minimo_exclusivo is not None and n <= minimo_exclusivo:
        raise ValueError(f"{campo} debe ser mayor a {minimo_exclusivo:g}.")
    if minimo is not None and n < minimo:
        raise ValueError(f"{campo} no puede ser menor a 0.")
    return n


def _fecha(valor):
    if isinstance(valor, datetime):
        return valor.date()
    if isinstance(valor, date):
        return valor
    try:
        return datetime.strptime(str(valor).strip(), "%Y-%m-%d").date()
    except ValueError:
        raise ValueError("La fecha de caducidad debe tener el formato AAAA-MM-DD.")


class Producto:
    def __init__(self, nombre, descripcion, precio_kg, stock_kg, stock_minimo, fecha_caducidad, id_producto=None):
        self._id_producto = id_producto
        self._nombre = nombre
        self._descripcion = descripcion or ""
        self._precio_kg = _numero(precio_kg, "El precio", minimo_exclusivo=0)
        self._stock_kg = _numero(stock_kg, "La cantidad", minimo=0)
        self._stock_minimo = _numero(stock_minimo, "El stock mínimo", minimo=0)
        self._fecha_caducidad = _fecha(fecha_caducidad)

    @classmethod
    def desde_fila(cls, fila):
        """Construye un Producto desde una fila SELECT * de la tabla producto."""
        return cls(fila[1], fila[2], fila[3], fila[4], fila[5], fila[6], id_producto=fila[0])

    @property
    def id_producto(self):
        return self._id_producto

    @id_producto.setter
    def id_producto(self, valor):
        self._id_producto = valor

    @property
    def nombre(self):
        return self._nombre

    @nombre.setter
    def nombre(self, valor):
        self._nombre = valor

    @property
    def descripcion(self):
        return self._descripcion

    @descripcion.setter
    def descripcion(self, valor):
        self._descripcion = valor or ""

    @property
    def precio_kg(self):
        return self._precio_kg

    @precio_kg.setter
    def precio_kg(self, valor):
        self._precio_kg = _numero(valor, "El precio", minimo_exclusivo=0)

    @property
    def stock_kg(self):
        return self._stock_kg

    @stock_kg.setter
    def stock_kg(self, valor):
        self._stock_kg = _numero(valor, "La cantidad", minimo=0)

    @property
    def stock_minimo(self):
        return self._stock_minimo

    @stock_minimo.setter
    def stock_minimo(self, valor):
        self._stock_minimo = _numero(valor, "El stock mínimo", minimo=0)

    @property
    def fecha_caducidad(self):
        return self._fecha_caducidad

    @fecha_caducidad.setter
    def fecha_caducidad(self, valor):
        self._fecha_caducidad = _fecha(valor)

    def alerta_caducidad(self):
        dias = (self._fecha_caducidad - date.today()).days
        if dias < 0:
            return f"¡CADUCADO hace {abs(dias)} día(s)!"
        if dias <= config.DIAS_ALERTA_CADUCIDAD:
            return f"¡POR CADUCAR en {dias} día(s)!"
        return "Caducidad OK"

    def alerta_stock(self):
        if self._stock_kg <= 0:
            return "AGOTADO (0 kg)"
        if self._stock_kg <= self._stock_minimo:
            return f"STOCK BAJO (Mín: {self._stock_minimo:g} kg)"
        return "Stock OK"

    def insertar(self):
        self._id_producto = ejecutar(
            """INSERT INTO producto
            (nombre, descripcion, precio_kg, stock_kg, stock_minimo, fecha_caducidad)
            VALUES (%s, %s, %s, %s, %s, %s)""",
            (self._nombre, self._descripcion, self._precio_kg, self._stock_kg,
             self._stock_minimo, self._fecha_caducidad),
        )
        return True

    def actualizar(self, id_producto=None):
        id_producto = id_producto or self._id_producto
        ejecutar(
            """UPDATE producto SET nombre=%s, descripcion=%s, precio_kg=%s,
            stock_kg=%s, stock_minimo=%s, fecha_caducidad=%s WHERE id_producto=%s""",
            (self._nombre, self._descripcion, self._precio_kg, self._stock_kg,
             self._stock_minimo, self._fecha_caducidad, id_producto),
        )
        return True

    @staticmethod
    def eliminar(id_producto):
        ejecutar("DELETE FROM producto WHERE id_producto=%s", (id_producto,))
        return True

    @staticmethod
    def consultar():
        return consultar("SELECT * FROM producto ORDER BY nombre")

    @staticmethod
    def buscar(id_producto):
        return consultar("SELECT * FROM producto WHERE id_producto=%s", (id_producto,))

    @staticmethod
    def registrar_entrada(id_producto, kg_recibidos, nueva_caducidad):
        kg = _numero(kg_recibidos, "Los kg recibidos", minimo_exclusivo=0)
        ejecutar(
            "UPDATE producto SET stock_kg = stock_kg + %s, fecha_caducidad = %s WHERE id_producto = %s",
            (kg, _fecha(nueva_caducidad), id_producto),
        )
        return True

    @staticmethod
    def registrar_merma(id_producto, kg_merma):
        kg = _numero(kg_merma, "Los kg de merma", minimo_exclusivo=0)
        ejecutar(
            "UPDATE producto SET stock_kg = GREATEST(0, stock_kg - %s) WHERE id_producto = %s",
            (kg, id_producto),
        )
        return True
