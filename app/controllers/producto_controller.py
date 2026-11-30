from datetime import date, timedelta

import config
from controllers.errores import ErrorAplicacion, protegido
from models.producto import Producto


class ProductoController:
    """Registro, inventario y administración de productos."""

    def __init__(self, auth):
        self._auth = auth

    # ---- valores por defecto para los formularios ----
    @staticmethod
    def caducidad_defecto():
        return str(date.today() + timedelta(days=config.DIAS_CADUCIDAD_DEFECTO))

    @staticmethod
    def stock_minimo_defecto():
        return f"{config.STOCK_MINIMO_DEFECTO:g}"

    def _construir(self, nombre, cantidad, precio, stock_minimo, caducidad, proveedor):
        nombre = nombre.strip()
        if not nombre:
            raise ErrorAplicacion("El nombre del producto es obligatorio.")
        if not str(cantidad).strip() or not str(precio).strip():
            raise ErrorAplicacion("Cantidad y precio son obligatorios.")
        return Producto(
            nombre,
            proveedor.strip() or "General",
            precio,
            cantidad,
            stock_minimo.strip() or config.STOCK_MINIMO_DEFECTO,
            caducidad.strip() or self.caducidad_defecto(),
        )

    @protegido
    def registrar(self, nombre, cantidad, precio, stock_minimo, caducidad, proveedor):
        self._auth.exigir_sesion()
        self._construir(nombre, cantidad, precio, stock_minimo, caducidad, proveedor).insertar()

    @protegido
    def inventario(self):
        """Filas listas para mostrar en la tabla de inventario."""
        self._auth.exigir_sesion()
        filas = []
        for fila in Producto.consultar():
            p = Producto.desde_fila(fila)
            estado = f"{p.alerta_stock()} | {p.alerta_caducidad()}"
            filas.append((p.id_producto, p.nombre, p.descripcion, f"${p.precio_kg:.2f}",
                          f"{p.stock_kg:.2f}", str(p.fecha_caducidad), estado))
        return filas

    @protegido
    def listar_admin(self, filtro=""):
        """Lista (id, texto) de productos que coinciden con el filtro."""
        self._auth.exigir_admin()
        filtro = filtro.lower().strip()
        resultado = []
        for fila in Producto.consultar():
            p = Producto.desde_fila(fila)
            if filtro and filtro not in p.nombre.lower() and filtro not in str(p.id_producto) \
                    and filtro not in p.descripcion.lower():
                continue
            texto = (f" ID: {p.id_producto} | {p.nombre} | ${p.precio_kg:.2f}/kg | "
                     f"Stock: {p.stock_kg:.2f}kg | Cad: {p.fecha_caducidad}")
            resultado.append((p.id_producto, texto))
        return resultado

    @protegido
    def obtener(self, id_producto):
        """Datos de un producto como diccionario de textos para el formulario."""
        self._auth.exigir_admin()
        filas = Producto.buscar(id_producto)
        if not filas:
            raise ErrorAplicacion("No se encontró el producto.")
        p = Producto.desde_fila(filas[0])
        return {
            "nombre": p.nombre,
            "cantidad": f"{p.stock_kg:g}",
            "precio": f"{p.precio_kg:g}",
            "stock_minimo": f"{p.stock_minimo:g}",
            "proveedor": p.descripcion,
            "caducidad": str(p.fecha_caducidad),
        }

    @protegido
    def modificar(self, id_producto, nombre, cantidad, precio, stock_minimo, caducidad, proveedor):
        self._auth.exigir_admin()
        p = self._construir(nombre, cantidad, precio, stock_minimo, caducidad, proveedor)
        p.actualizar(id_producto)
