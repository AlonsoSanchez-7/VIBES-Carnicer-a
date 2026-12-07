from tkinter import ttk

# Colores tomados del diseño de Figma
COLOR_ENCABEZADO = "#8B0000"
COLOR_ENCABEZADO_OSCURO = "#5C0000"
COLOR_FONDO = "#FFF8DC"
COLOR_BOTON = "#4F6E57"
COLOR_TEXTO_BOTON = "#FFF8DC"
COLOR_TEXTO = "#3B1F0B"
COLOR_FILA_GRIS = "#D9D9D9"

# Colores de los avisos de inventario
COLOR_CADUCADO = "#F5A3A3"
COLOR_TEXTO_CADUCADO = "#7A0000"
COLOR_POR_CADUCAR = "#FFE08A"
COLOR_STOCK_BAJO = "#BFD9F2"

FUENTE_TITULO = ("Papyrus", 22, "bold")
FUENTE_MARCA = ("Papyrus", 20, "bold")
FUENTE_TEXTO = ("Georgia", 11)
FUENTE_NEGRITA = ("Georgia", 11, "bold")
FUENTE_BOTON = ("Georgia", 11)
FUENTE_BOTON_GRANDE = ("Papyrus", 16, "bold")


def configurar_estilos():
    """Estilo de las tablas (Treeview) del sistema."""
    estilo = ttk.Style()
    estilo.configure(
        "Treeview",
        rowheight=26,
        font=FUENTE_TEXTO,
        background=COLOR_FONDO,
        fieldbackground=COLOR_FONDO,
    )
    estilo.configure("Treeview.Heading", font=FUENTE_NEGRITA)

    def sin_error_de_colores(opcion):
        return [
            elemento
            for elemento in estilo.map("Treeview", query_opt=opcion)
            if elemento[:2] != ("!disabled", "!selected")
        ]

    # Corrección conocida para que las filas de color se vean en algunas versiones
    estilo.map(
        "Treeview",
        foreground=sin_error_de_colores("foreground"),
        background=sin_error_de_colores("background"),
    )
