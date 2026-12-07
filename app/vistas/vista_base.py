from tkinter import (
    Button,
    Canvas,
    Frame,
    Label,
    Scrollbar,
    TclError,
    messagebox,
    ttk,
)

from vistas import estilos


class VistaBase:
    """Lo que comparten todas las pantallas: encabezado, botones, tablas y mensajes."""

    def __init__(self, ventana, aplicacion):
        self.ventana = ventana
        self.aplicacion = aplicacion

    # .... Partes comunes de las pantallas ....

    def borrar_pantalla(self):
        self.ventana.unbind_all("<MouseWheel>")
        for widget in self.ventana.winfo_children():
            widget.destroy()

    def crear_encabezado(self, comando_menu="menu", mostrar_usuario=True):
        """Barra roja de arriba con el logo, el botón Menu y el usuario."""
        barra = Frame(self.ventana, bg=estilos.COLOR_ENCABEZADO, height=48)
        barra.pack(fill="x")
        barra.pack_propagate(False)
        if self.aplicacion.logo_pequeno is not None:
            Label(
                barra, image=self.aplicacion.logo_pequeno, bg=estilos.COLOR_ENCABEZADO
            ).pack(side="left", padx=8)
        if comando_menu is not None:
            if comando_menu == "menu":
                comando_menu = self.aplicacion.mostrar_menu
            Button(
                barra,
                text="Menu",
                command=comando_menu,
                bg=estilos.COLOR_ENCABEZADO_OSCURO,
                fg=estilos.COLOR_FONDO,
                activebackground=estilos.COLOR_ENCABEZADO_OSCURO,
                activeforeground=estilos.COLOR_FONDO,
                font=estilos.FUENTE_BOTON,
                bd=0,
                width=10,
            ).pack(side="left", padx=10)
        if mostrar_usuario and self.aplicacion.usuario_actual is not None:
            datos = self.aplicacion.usuario_actual
            Label(
                barra,
                text=f"Usuario: {datos[1]} ({datos[2]})",
                bg=estilos.COLOR_ENCABEZADO,
                fg=estilos.COLOR_FONDO,
                font=estilos.FUENTE_TEXTO,
            ).pack(side="right", padx=12)

    def crear_pie(self):
        Frame(self.ventana, bg=estilos.COLOR_ENCABEZADO, height=24).pack(
            side="bottom", fill="x"
        )

    def crear_titulo(self, texto):
        Label(
            self.ventana,
            text=texto,
            font=estilos.FUENTE_TITULO,
            bg=estilos.COLOR_ENCABEZADO,
            fg=estilos.COLOR_FONDO,
        ).pack(fill="x", padx=60, pady=(14, 8))

    def crear_marca(self, padre=None):
        """Cuadro con el nombre de la carnicería y su lema."""
        marco = Frame(
            padre if padre is not None else self.ventana,
            bg=estilos.COLOR_FONDO,
            highlightbackground="gray",
            highlightthickness=1,
        )
        marco.pack(pady=(14, 14), ipadx=60, ipady=6)
        Label(
            marco,
            text="CARNICERIA S.G.",
            font=estilos.FUENTE_MARCA,
            bg=estilos.COLOR_FONDO,
            fg=estilos.COLOR_TEXTO,
        ).pack(pady=(6, 0))
        Label(
            marco,
            text="Con el producto y la atención que usted se merece",
            font=estilos.FUENTE_TEXTO,
            bg=estilos.COLOR_FONDO,
            fg=estilos.COLOR_TEXTO,
        ).pack()

    def crear_boton(self, padre, texto, comando, ancho=14):
        return Button(
            padre,
            text=texto,
            command=comando,
            width=ancho,
            bg=estilos.COLOR_BOTON,
            fg=estilos.COLOR_TEXTO_BOTON,
            activebackground=estilos.COLOR_BOTON,
            activeforeground=estilos.COLOR_TEXTO_BOTON,
            font=estilos.FUENTE_BOTON,
            bd=0,
            cursor="hand2",
        )

    def crear_etiqueta(self, padre, texto, negrita=False):
        return Label(
            padre,
            text=texto,
            bg=estilos.COLOR_FONDO,
            fg=estilos.COLOR_TEXTO,
            font=estilos.FUENTE_NEGRITA if negrita else estilos.FUENTE_TEXTO,
        )

    def crear_tabla(self, padre, columnas, anchos, alto):
        """Tabla con barra de desplazamiento. Regresa el Treeview."""
        marco = Frame(padre, bg=estilos.COLOR_FONDO)
        marco.pack(padx=40, pady=6, fill="both", expand=True)
        tabla = ttk.Treeview(marco, columns=columnas, show="headings", height=alto)
        for columna, ancho in zip(columnas, anchos):
            tabla.heading(columna, text=columna)
            tabla.column(columna, width=ancho, anchor="center")
        barra = Scrollbar(marco, orient="vertical", command=tabla.yview)
        tabla.configure(yscrollcommand=barra.set)
        tabla.pack(side="left", fill="both", expand=True)
        barra.pack(side="right", fill="y")
        tabla.tag_configure("par", background=estilos.COLOR_FILA_GRIS)
        tabla.tag_configure("impar", background=estilos.COLOR_FONDO)
        return tabla

    def llenar_tabla(self, tabla, filas):
        for fila in tabla.get_children():
            tabla.delete(fila)
        for numero, valores in enumerate(filas):
            etiqueta = "par" if numero % 2 == 0 else "impar"
            tabla.insert("", "end", values=valores, tags=(etiqueta,))

    def crear_zona_desplazable(self, alto):
        """Zona con barra de desplazamiento para listas con botones por renglón."""
        marco = Frame(
            self.ventana,
            bg=estilos.COLOR_FONDO,
            highlightbackground="gray",
            highlightthickness=1,
        )
        marco.pack(padx=60, pady=6, fill="both", expand=True)
        lienzo = Canvas(
            marco, bg=estilos.COLOR_FONDO, height=alto, highlightthickness=0
        )
        barra = Scrollbar(marco, orient="vertical", command=lienzo.yview)
        interior = Frame(lienzo, bg=estilos.COLOR_FONDO)
        interior.bind(
            "<Configure>", lambda e: lienzo.configure(scrollregion=lienzo.bbox("all"))
        )
        ventana_interior = lienzo.create_window((0, 0), window=interior, anchor="nw")
        lienzo.bind(
            "<Configure>", lambda e: lienzo.itemconfig(ventana_interior, width=e.width)
        )
        lienzo.configure(yscrollcommand=barra.set)

        def desplazar(evento):
            try:
                lienzo.yview_scroll(int(-evento.delta / 120), "units")
            except TclError:
                pass

        lienzo.bind("<Enter>", lambda e: lienzo.bind_all("<MouseWheel>", desplazar))
        lienzo.bind("<Leave>", lambda e: lienzo.unbind_all("<MouseWheel>"))
        lienzo.pack(side="left", fill="both", expand=True)
        barra.pack(side="right", fill="y")
        return interior

    # .... Mensajes ....

    def mostrar_error(self, texto):
        messagebox.showerror(title=":: Verifique por favor ::", message=texto)

    def mostrar_aviso(self, texto):
        messagebox.showinfo(title=":: Aviso ::", message=texto)

    def confirmacion(self, texto):
        return messagebox.askyesno(title=":: Confirmar acción ::", message=texto)

    def respuesta_sql(self, respuesta):
        if respuesta:
            messagebox.showinfo(
                title=":: Exitoso ::", message="...¡Acción realizada con éxito!..."
            )
        else:
            messagebox.showerror(
                title=":: Verifique por favor ::",
                message="...¡Esta acción no pudo realizarse en este momento!...",
            )
