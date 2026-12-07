from controladores.productos_controlador import ProductosControlador
from controladores.validaciones import convertir_decimal, convertir_fecha, redondear
from modelos.baja_producto import BajaProducto
from modelos.producto import Producto


class AdministracionControlador:
    def consultar_productos_controlador(self):
        filas = Producto.consultar_con_caducidad(self.buscador.get().strip())
        self.mostrar_lista_productos(filas)

    def eliminar_producto_controlador(self, id_producto, nombre):
        tiene_ventas = Producto.tiene_ventas(id_producto)
        if tiene_ventas:
            aviso = (
                f"¿Eliminar el producto {nombre}?\n\n"
                "Ya tiene ventas, así que se quita de las listas y de Ventas, "
                "pero sus ventas anteriores se conservan en los cortes.\n"
                "Si le quedan kilogramos, se registran como merma."
            )
        else:
            aviso = (
                f"¿Eliminar el producto {nombre}?\n\n"
                "Se borrarán también sus lotes y sus mermas.\n"
                "Esta acción no se puede deshacer."
            )
        if not self.confirmacion(aviso):
            return
        if tiene_ventas:
            respuesta = Producto.desactivar(
                id_producto, self.aplicacion.usuario_actual[0]
            )
        else:
            respuesta = Producto.eliminar(id_producto)
        self.respuesta_sql(respuesta)
        if respuesta:
            self.mostrar()

    def cargar_producto_controlador(self):
        registro = Producto.buscar(self.id_producto)
        if len(registro) == 0:
            self.mostrar_error("No se encontró el producto.")
            self.aplicacion.mostrar_administracion()
            return
        self.stock_original = registro[0][2]
        self.nombre.set(registro[0][1])
        self.cantidad.set(f"{registro[0][2]:.3f}")
        self.precio.set(f"{registro[0][3]:.2f}")
        self.stock_minimo.set(f"{registro[0][4]:.3f}")
        self.descripcion.set(registro[0][5] or "")
        self.fecha_caducidad.set(str(registro[0][6]) if registro[0][6] else "")

    def modificar_producto_controlador(self):
        datos = ProductosControlador.leer_formulario(self, permitir_cero=True)
        if datos is None:
            return
        nombre, cantidad, precio, minimo = datos
        texto_fecha = self.fecha_caducidad.get().strip()
        fecha = convertir_fecha(texto_fecha)
        if texto_fecha != "" and fecha is None:
            self.mostrar_error("Escriba la fecha de caducidad así: AAAA-MM-DD.")
            return
        if cantidad > self.stock_original and fecha is None:
            self.mostrar_error(
                "Subió el stock: escriba la fecha de caducidad de lo que entra."
            )
            return
        producto1 = Producto(
            nombre, cantidad, precio, minimo, self.descripcion.get().strip()
        )
        respuesta = producto1.actualizar(self.id_producto, fecha)
        self.respuesta_sql(respuesta)
        if respuesta:
            self.aplicacion.mostrar_administracion()
        del producto1

    def registrar_merma_controlador(self):
        kilogramos = convertir_decimal(self.merma_kilogramos.get())
        motivo = self.merma_motivo.get().strip()
        if kilogramos is None or kilogramos <= 0:
            self.mostrar_error("Los kilogramos deben ser un número mayor que cero.")
            return
        if motivo == "" or len(motivo) > 200:
            self.mostrar_error("Escriba el motivo de la merma (máximo 200 letras).")
            return
        if not self.confirmacion(
            "Esta acción no se puede deshacer.\n¿Registrar la merma y descontar "
            "el producto del inventario?"
        ):
            return
        baja1 = BajaProducto(
            self.id_producto,
            self.aplicacion.usuario_actual[0],
            redondear(kilogramos, 3),
            motivo,
        )
        respuesta = baja1.insertar()
        self.respuesta_sql(respuesta)
        if respuesta:
            self.ventana_merma.destroy()
            self.mostrar_modificar(self.id_producto)
        del baja1
