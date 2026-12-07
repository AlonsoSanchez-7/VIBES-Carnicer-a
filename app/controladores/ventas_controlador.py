from controladores.validaciones import (
    convertir_decimal,
    formatear_dinero,
    redondear,
)
from modelos.detalle_venta import DetalleVenta
from modelos.lote import Lote
from modelos.producto import Producto
from modelos.venta import Venta


class VentasControlador:
    def cargar_productos_controlador(self):
        """Carga los productos con sus kg disponibles desde la base de datos."""
        self.lista_base = Producto.consultar_para_venta()
        VentasControlador.actualizar_lista_productos(self)

    def disponible_controlador(self, producto):
        """Kg por vender: los disponibles menos los que ya están en la venta."""
        en_la_venta = sum(
            linea[0].kilogramos
            for linea in self.lineas
            if linea[0].id_producto == producto[0]
        )
        return producto[5] - en_la_venta

    def actualizar_lista_productos(self):
        """La lista muestra: código - nombre (kg disponibles)."""
        self.productos = {}
        for producto in self.lista_base:
            disponible = VentasControlador.disponible_controlador(self, producto)
            texto = f"{producto[1]} - {producto[2]}   ({disponible:.3f} kg)"
            self.productos[texto] = producto
        self.producto["values"] = list(self.productos.keys())

    def filtrar_productos_controlador(self, evento=None):
        """Filtra la lista mientras se escribe parte del nombre o del código."""
        escrito = self.producto.get().strip().lower()
        self.producto["values"] = [
            texto for texto in self.productos if escrito in texto.lower()
        ]

    def buscar_producto_controlador(self):
        """Regresa el producto elegido o escrito, o None si no hay uno claro."""
        escrito = self.producto.get().strip()
        if escrito in self.productos:
            return self.productos[escrito]
        # También sirve escribir solo el código o solo el nombre
        buscado = escrito.split(" - ")[0].strip().lower()
        coincidencias = [
            producto
            for producto in self.lista_base
            if buscado in (producto[1].lower(), producto[2].lower())
        ]
        if len(coincidencias) == 1:
            return coincidencias[0]
        return None

    def mostrar_precio_controlador(self, evento=None):
        producto = VentasControlador.buscar_producto_controlador(self)
        if producto is None:
            self.precio_texto.set("")
        else:
            disponible = VentasControlador.disponible_controlador(self, producto)
            self.precio_texto.set(
                f"Precio por kg: {formatear_dinero(producto[4])}"
                f"     Disponible: {disponible:.3f} kg"
            )

    def agregar_linea_controlador(self, evento=None):
        producto = VentasControlador.buscar_producto_controlador(self)
        if producto is None:
            self.mostrar_error("Elija un producto de la lista.")
            return
        kilogramos = convertir_decimal(self.kilogramos.get())
        if kilogramos is None or redondear(kilogramos, 3) <= 0:
            self.mostrar_error("El peso debe ser un número mayor que cero.")
            return
        kilogramos = redondear(kilogramos, 3)
        en_la_venta = sum(
            linea[0].kilogramos
            for linea in self.lineas
            if linea[0].id_producto == producto[0]
        )
        disponible = Lote.cantidad_vendible(producto[0])
        if kilogramos + en_la_venta > disponible:
            self.mostrar_error(
                f"Inventario insuficiente. Disponible para vender: {disponible:.3f} kg."
            )
            return
        detalle1 = DetalleVenta(producto[0], kilogramos, producto[4])
        self.lineas.append((detalle1, producto))
        self.kilogramos.delete(0, "end")
        self.producto.set("")
        self.precio_texto.set("")
        self.actualizar_tabla_venta()
        VentasControlador.actualizar_lista_productos(self)
        self.producto.focus()

    def quitar_linea_controlador(self):
        seleccion = self.tabla.selection()
        if len(seleccion) == 0:
            self.mostrar_error("Seleccione el renglón que desea quitar.")
            return
        if self.confirmacion("¿Quitar el producto seleccionado de la venta?"):
            del self.lineas[self.tabla.index(seleccion[0])]
            self.actualizar_tabla_venta()
            VentasControlador.actualizar_lista_productos(self)

    def confirmar_venta_controlador(self):
        if len(self.lineas) == 0:
            self.mostrar_error("Agregue al menos un producto a la venta.")
            return
        detalles = [linea[0] for linea in self.lineas]
        venta1 = Venta(self.aplicacion.usuario_actual[0], self.forma_pago.get())
        id_venta = venta1.registrar(detalles)
        if id_venta == 0:
            self.mostrar_error(
                "No se pudo registrar la venta. Revise el inventario e inténtelo "
                "de nuevo."
            )
        else:
            self.mostrar_ticket(VentasControlador.armar_ticket(id_venta))
            self.mostrar()
        del venta1

    @staticmethod
    def armar_ticket(id_venta):
        """Arma el texto del ticket de una venta ya guardada."""
        ticket = Venta.consultar_ticket(id_venta)[0]
        fecha = ticket[1].strftime("%Y-%m-%d %H:%M")
        renglones = DetalleVenta.consultar(id_venta)
        linea = "-" * 42
        texto = [
            "CARNICERIA S.G.".center(42),
            "Con el producto y la atención".center(42),
            "que usted se merece".center(42),
            linea,
            f"Ticket No.: {ticket[0]}",
            f"Fecha: {fecha}",
            f"Atendió: {ticket[4]}",
            linea,
        ]
        for nombre, kilogramos, precio, importe in renglones:
            texto.append(nombre)
            detalle = f"   {kilogramos:.3f} kg x {formatear_dinero(precio)}"
            texto.append(detalle.ljust(28) + formatear_dinero(importe).rjust(14))
        texto.append(linea)
        texto.append(("TOTAL: " + formatear_dinero(ticket[2])).rjust(42))
        texto.append(f"Forma de pago: {ticket[3]}")
        texto.append(linea)
        texto.append("¡Gracias por su compra!".center(42))
        return "\n".join(texto)

    @staticmethod
    def calcular_total_controlador(lineas):
        """Total de la venta a partir de los renglones que están en pantalla."""
        return Venta.calcular_total([linea[0] for linea in lineas])
