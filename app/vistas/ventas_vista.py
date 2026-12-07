from tkinter import Entry, Frame, StringVar, Text, Toplevel, ttk

from controladores.validaciones import formatear_dinero
from controladores.ventas_controlador import VentasControlador
from vistas import estilos
from vistas.vista_base import VistaBase

FORMAS_DE_PAGO = ("Efectivo", "Tarjeta", "Transferencia")


class VentasVista(VistaBase):
    """Registro de ventas por peso con cálculo de subtotales, total y ticket."""

    def mostrar(self):
        self.lineas = []
        self.borrar_pantalla()
        self.crear_encabezado(comando_menu=self.regresar)
        self.crear_pie()
        self.crear_titulo("VENTAS")

        barra = Frame(self.ventana, bg=estilos.COLOR_FONDO)
        barra.pack(fill="x", padx=40, pady=6)
        self.crear_etiqueta(barra, "Producto:").pack(side="left", padx=4)
        self.producto = ttk.Combobox(barra, width=38, font=estilos.FUENTE_TEXTO)
        self.producto.pack(side="left", padx=4, fill="x", expand=True)
        VentasControlador.cargar_productos_controlador(self)
        self.producto.bind(
            "<KeyRelease>",
            lambda e: VentasControlador.filtrar_productos_controlador(self),
        )
        self.producto.bind(
            "<<ComboboxSelected>>",
            lambda e: VentasControlador.mostrar_precio_controlador(self),
        )
        self.crear_etiqueta(barra, "Kg:").pack(side="left", padx=4)
        self.kilogramos = Entry(barra, width=10, font=estilos.FUENTE_TEXTO)
        self.kilogramos.pack(side="left", padx=4)
        self.kilogramos.bind(
            "<Return>", lambda e: VentasControlador.agregar_linea_controlador(self)
        )
        self.crear_boton(
            barra,
            "+ Agregar",
            lambda: VentasControlador.agregar_linea_controlador(self),
            10,
        ).pack(side="left", padx=8)
        self.precio_texto = StringVar()
        etiqueta_precio = self.crear_etiqueta(self.ventana, "")
        etiqueta_precio.config(textvariable=self.precio_texto)
        etiqueta_precio.pack()

        self.tabla = self.crear_tabla(
            self.ventana,
            (
                "Clave",
                "Producto",
                "Corte",
                "Precio por kg",
                "Cantidad (kg)",
                "Subtotal",
            ),
            (70, 200, 190, 100, 110, 100),
            8,
        )

        pie = Frame(self.ventana, bg=estilos.COLOR_FONDO)
        pie.pack(fill="x", padx=40, pady=6)
        self.crear_boton(
            pie,
            "Quitar Seleccionado",
            lambda: VentasControlador.quitar_linea_controlador(self),
            20,
        ).pack(side="left")
        self.total_texto = StringVar(value=formatear_dinero(0))
        total = Entry(
            pie, textvariable=self.total_texto, state="readonly", width=14,
            font=estilos.FUENTE_NEGRITA, justify="right",
        )
        total.pack(side="right")
        self.crear_etiqueta(pie, "TOTAL:", True).pack(side="right", padx=6)
        self.forma_pago = ttk.Combobox(
            pie,
            values=FORMAS_DE_PAGO,
            state="readonly",
            width=14,
            font=estilos.FUENTE_TEXTO,
        )
        self.forma_pago.set(FORMAS_DE_PAGO[0])
        self.forma_pago.pack(side="right", padx=(0, 20))
        self.crear_etiqueta(pie, "Forma de pago:").pack(side="right", padx=6)

        botones = Frame(self.ventana, bg=estilos.COLOR_FONDO)
        botones.pack(pady=10)
        self.crear_boton(botones, "Regresar", self.regresar).pack(side="left", padx=14)
        self.crear_boton(
            botones,
            "Confirmar",
            lambda: VentasControlador.confirmar_venta_controlador(self),
        ).pack(side="left", padx=14)
        self.producto.focus()

    def actualizar_tabla_venta(self):
        filas = []
        for detalle, producto in self.lineas:
            filas.append(
                (
                    producto[1],
                    producto[2],
                    producto[3] or "",
                    formatear_dinero(detalle.precio_kg),
                    f"{detalle.kilogramos:.3f}",
                    formatear_dinero(detalle.calcular_importe()),
                )
            )
        self.llenar_tabla(self.tabla, filas)
        self.total_texto.set(
            formatear_dinero(VentasControlador.calcular_total_controlador(self.lineas))
        )

    def regresar(self):
        if len(self.lineas) > 0 and not self.confirmacion(
            "Hay productos en la venta sin cobrar.\n¿Desea salir y perder esta venta?"
        ):
            return
        self.aplicacion.mostrar_menu()

    def mostrar_ticket(self, texto):
        ventana = Toplevel(self.ventana)
        ventana.title("Venta Registrada - Ticket")
        ventana.configure(bg=estilos.COLOR_FONDO)
        ventana.resizable(False, False)
        ventana.transient(self.ventana)
        ticket = Text(ventana, width=44, height=22, font=("Courier New", 10))
        ticket.insert("1.0", texto)
        ticket.config(state="disabled")
        ticket.pack(padx=14, pady=12)
        self.crear_boton(ventana, "Cerrar", ventana.destroy).pack(pady=(0, 12))
        ventana.grab_set()
