from tkinter import Entry, Frame

from controladores.productos_controlador import ProductosControlador
from vistas import estilos
from vistas.vista_base import VistaBase

CAMPOS = [
    ("*Nombre:", "nombre"),
    ("*Cantidad (kg):", "cantidad"),
    ("*Precio ($/kg):", "precio"),
    ("Stock mínimo (kg):", "stock_minimo"),
    ("Proveedor / Descripción:", "descripcion"),
    ("*Fecha de caducidad (AAAA-MM-DD):", "fecha_caducidad"),
]


class ProductosVista(VistaBase):
    """Registro de un producto nuevo o entrada de inventario de uno existente."""

    def mostrar(self):
        self.borrar_pantalla()
        self.crear_encabezado()
        self.crear_titulo("PRODUCTOS")
        formulario = Frame(
            self.ventana,
            bg=estilos.COLOR_FONDO,
            highlightbackground="gray",
            highlightthickness=1,
        )
        formulario.pack(padx=60, pady=10, fill="x")
        formulario.columnconfigure(1, weight=1)
        for numero, (texto, nombre) in enumerate(CAMPOS):
            fondo = estilos.COLOR_FILA_GRIS if numero % 2 == 0 else estilos.COLOR_FONDO
            etiqueta = self.crear_etiqueta(formulario, texto)
            etiqueta.config(bg=fondo, anchor="w")
            etiqueta.grid(row=numero, column=0, sticky="nsew", ipady=8, ipadx=8)
            campo = Entry(formulario, font=estilos.FUENTE_TEXTO)
            campo.grid(row=numero, column=1, sticky="ew", padx=10, pady=6)
            setattr(self, nombre, campo)
        self.nombre.focus()
        self.crear_etiqueta(
            self.ventana,
            "Los campos con * son obligatorios. Si el producto ya existe, "
            "se registra como entrada de inventario.",
        ).pack(pady=4)
        botones = Frame(self.ventana, bg=estilos.COLOR_FONDO)
        botones.pack(pady=16)
        self.crear_boton(botones, "Regresar", self.aplicacion.mostrar_menu).pack(
            side="left", padx=14
        )
        self.crear_boton(
            botones,
            "Registrar",
            lambda: ProductosControlador.insertar_producto_controlador(self),
        ).pack(side="left", padx=14)
