from datetime import date
from decimal import Decimal

from controladores.validaciones import convertir_decimal, convertir_fecha, redondear
from modelos.producto import Producto


class ProductosControlador:
    @staticmethod
    def leer_formulario(vista, permitir_cero=False):
        """Lee y valida el formulario. Regresa los datos o None si hay un error.

        Al registrar, la cantidad debe ser mayor que cero. Al modificar se permite
        cero, porque un producto puede quedarse sin stock (por ejemplo, por una merma).
        """
        nombre = vista.nombre.get().strip()
        cantidad = convertir_decimal(vista.cantidad.get())
        precio = convertir_decimal(vista.precio.get())
        texto_minimo = vista.stock_minimo.get().strip()
        minimo = Decimal(0) if texto_minimo == "" else convertir_decimal(texto_minimo)
        if nombre == "" or len(nombre) > 100:
            vista.mostrar_error("Escriba el nombre del producto (máximo 100 letras).")
        elif cantidad is None or cantidad < 0 or (cantidad == 0 and not permitir_cero):
            if permitir_cero:
                vista.mostrar_error("La cantidad debe ser un número (cero o mayor).")
            else:
                vista.mostrar_error("La cantidad debe ser un número mayor que cero.")
        elif precio is None or precio <= 0:
            vista.mostrar_error("El precio debe ser un número mayor que cero.")
        elif minimo is None or minimo < 0:
            vista.mostrar_error("El stock mínimo debe ser un número (cero o mayor).")
        else:
            return nombre, redondear(cantidad, 3), redondear(precio, 2), minimo
        return None

    def insertar_producto_controlador(self):
        datos = ProductosControlador.leer_formulario(self)
        if datos is None:
            return
        nombre, cantidad, precio, minimo = datos
        fecha = convertir_fecha(self.fecha_caducidad.get())
        if fecha is None:
            self.mostrar_error("Escriba la fecha de caducidad así: AAAA-MM-DD.")
            return
        if fecha < date.today():
            self.mostrar_error("La fecha de caducidad no puede ser anterior a hoy.")
            return
        descripcion = self.descripcion.get().strip()
        producto1 = Producto(nombre, cantidad, precio, minimo, descripcion)
        existentes = Producto.buscar_por_nombre(nombre)
        if len(existentes) > 0:
            if existentes[0][1] == 0:
                pregunta = (
                    "Ese producto fue eliminado antes.\n¿Desea volver a activarlo "
                    "con esta entrada de inventario?"
                )
            else:
                pregunta = (
                    "Ese producto ya existe.\n¿Desea registrar una entrada de "
                    "inventario y actualizar su precio?"
                )
            if not self.confirmacion(pregunta):
                return
            respuesta = producto1.agregar_entrada(existentes[0][0], fecha)
        else:
            respuesta = producto1.insertar(fecha)
        self.respuesta_sql(respuesta)
        if respuesta:
            self.mostrar()
        del producto1
