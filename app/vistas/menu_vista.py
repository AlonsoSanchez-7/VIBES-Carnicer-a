from tkinter import Button, Frame, Label, Toplevel

from controladores.alertas_controlador import AlertasControlador
from vistas import estilos
from vistas.vista_base import VistaBase


class MenuVista(VistaBase):
    """Menú principal y ventana de avisos de caducidad y stock bajo."""

    def mostrar(self):
        self.borrar_pantalla()
        self.crear_encabezado(comando_menu=None)
        contenido = Frame(self.ventana, bg=estilos.COLOR_FONDO)
        contenido.pack(expand=True)
        self.crear_marca(contenido)
        marco = Frame(contenido, bg=estilos.COLOR_FONDO)
        marco.pack(pady=10)
        opciones = [
            ("Productos", self.aplicacion.mostrar_productos),
            ("Ventas", self.aplicacion.mostrar_ventas),
        ]
        if self.aplicacion.es_administrador():
            opciones.insert(
                0, ("Administración", lambda: self.aplicacion.ir_a("administracion"))
            )
            opciones.insert(2, ("Corte", lambda: self.aplicacion.ir_a("corte")))
        for texto, comando in opciones:
            Button(
                marco,
                text=texto,
                command=comando,
                width=26,
                bg=estilos.COLOR_BOTON,
                fg=estilos.COLOR_TEXTO_BOTON,
                activebackground=estilos.COLOR_BOTON,
                activeforeground=estilos.COLOR_TEXTO_BOTON,
                font=estilos.FUENTE_BOTON_GRANDE,
                bd=0,
                cursor="hand2",
            ).pack(pady=7)
        self.crear_boton(marco, "Salir", self.aplicacion.preguntar_salida, 10).pack(
            pady=14
        )
        # Al entrar al sistema se avisa de lo que está por caducar o ya caducó
        if not self.aplicacion.alertas_mostradas:
            self.aplicacion.alertas_mostradas = True
            self.ventana.after(300, self.mostrar_alertas)

    def mostrar_alertas(self):
        avisos = AlertasControlador.obtener_alertas_controlador(self)
        if len(avisos) == 0:
            return
        caducados = len([aviso for aviso in avisos if aviso[1] == "caducado"])
        por_caducar = len([aviso for aviso in avisos if aviso[1] == "por_caducar"])
        stock_bajo = len([aviso for aviso in avisos if aviso[1] == "stock_bajo"])

        ventana = Toplevel(self.ventana)
        ventana.title(":: Avisos de inventario ::")
        ventana.configure(bg=estilos.COLOR_FONDO)
        ventana.geometry("760x430")
        ventana.resizable(False, False)
        ventana.transient(self.ventana)

        self.crear_etiqueta(
            ventana,
            f"Caducados: {caducados}    Por caducar: {por_caducar}    "
            f"Stock bajo: {stock_bajo}",
            True,
        ).pack(pady=(12, 6))
        tabla = self.crear_tabla(
            ventana,
            ("Producto", "Cantidad (kg)", "Caducidad", "Estado"),
            (200, 110, 110, 250),
            11,
        )
        tabla.tag_configure(
            "caducado",
            background=estilos.COLOR_CADUCADO,
            foreground=estilos.COLOR_TEXTO_CADUCADO,
        )
        tabla.tag_configure("por_caducar", background=estilos.COLOR_POR_CADUCAR)
        tabla.tag_configure("stock_bajo", background=estilos.COLOR_STOCK_BAJO)
        for valores, color in avisos:
            tabla.insert("", "end", values=valores, tags=(color,))

        leyenda = Frame(ventana, bg=estilos.COLOR_FONDO)
        leyenda.pack(pady=4)
        for texto, color in (
            ("Ya caducado", estilos.COLOR_CADUCADO),
            ("Por caducar (2 días o menos)", estilos.COLOR_POR_CADUCAR),
            ("Stock bajo", estilos.COLOR_STOCK_BAJO),
        ):
            Label(
                leyenda, text=texto, bg=color, font=estilos.FUENTE_TEXTO, padx=8
            ).pack(side="left", padx=6)
        self.crear_boton(ventana, "Entendido", ventana.destroy).pack(pady=8)
        ventana.grab_set()
