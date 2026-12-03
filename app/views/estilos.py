<<<<<<< HEAD
"""Colores y widgets reutilizables por todas las vistas."""
=======
>>>>>>> 19b6074b7a051560488b0c8cc06ebbd94e2ed51a
from tkinter import Frame, Label, Button

COLOR_GUINDA = "#7A1C1C"
COLOR_CREMA = "#FAF2DB"
COLOR_BLANCO = "#FFFFFF"
COLOR_BOTON = "#4A6B53"
COLOR_BOTON_HOVER = "#3B5542"
COLOR_TEXTO = "#2B2B2B"
COLOR_BORDE = "#C5BCA0"
COLOR_FILA = "#E8E1CC"


def boton(padre, texto, comando, ancho=18, alto=1, fuente=("Georgia", 10)):
    return Button(
        padre, text=texto, command=comando, bg=COLOR_BOTON, fg=COLOR_BLANCO,
        activebackground=COLOR_BOTON_HOVER, activeforeground=COLOR_BLANCO,
        font=fuente, width=ancho, height=alto, relief="flat", cursor="hand2",
    )


def barra_superior(app, mostrar_menu=False, comando_menu=None):
    barra = Frame(app.ventana, bg=COLOR_GUINDA, height=45)
    barra.pack(fill="x")
    barra.pack_propagate(False)

    if app.logo_mini:
        lbl = Label(barra, image=app.logo_mini, bg=COLOR_GUINDA)
        lbl.image = app.logo_mini
        lbl.pack(side="left", padx=10, pady=4)
    else:
        Label(barra, text=" 🐂 SG ", bg=COLOR_BLANCO, fg=COLOR_GUINDA,
              font=("Georgia", 11, "bold")).pack(side="left", padx=12, pady=8)

    if mostrar_menu and comando_menu:
        Button(barra, text="Menú", command=comando_menu, bg="#4A2525", fg=COLOR_BLANCO,
               font=("Georgia", 9, "bold"), relief="flat", cursor="hand2").pack(side="left", padx=5, pady=8)

    texto = app.auth.texto_usuario()
    if texto:
        Label(barra, text=texto, bg=COLOR_GUINDA, fg=COLOR_BLANCO,
              font=("Segoe UI", 9, "bold")).pack(side="right", padx=15)


def titulo_principal(ventana, fondo=COLOR_CREMA):
    marco = Frame(ventana, bg=fondo, highlightbackground=COLOR_BORDE,
                  highlightthickness=1, padx=45, pady=12)
    marco.pack(pady=(20, 12))
    Label(marco, text="CARNICERIA S.G.", bg=fondo, fg=COLOR_TEXTO,
          font=("Georgia", 18, "bold")).pack()
    Label(marco, text="Con el producto y la atención que usted se merece", bg=fondo,
          fg="#4A4538", font=("Georgia", 10, "italic")).pack(pady=(2, 0))


def titulo_seccion(ventana, texto):
    marco = Frame(ventana, bg=COLOR_GUINDA, padx=20, pady=6)
    marco.pack(pady=(12, 10), fill="x", padx=40)
    Label(marco, text=texto, bg=COLOR_GUINDA, fg=COLOR_BLANCO, font=("Georgia", 14, "bold")).pack()


def campo_formulario(padre, etiqueta, ancho_etiqueta, ancho_entrada, valor=""):
    """Fila etiqueta + Entry. Devuelve el Entry."""
    from tkinter import Entry
    fila = Frame(padre, bg=COLOR_CREMA, relief="solid", bd=1)
    fila.pack(pady=3, fill="x")
    Label(fila, text=f"  {etiqueta}", width=ancho_etiqueta, anchor="w", bg=COLOR_FILA,
          font=("Segoe UI", 9, "bold")).pack(side="left", fill="y", padx=(0, 10))
    ent = Entry(fila, width=ancho_entrada, relief="flat", bg=COLOR_BLANCO, font=("Segoe UI", 10))
    ent.insert(0, valor)
    ent.pack(side="left", padx=10, pady=4, ipady=2, fill="x", expand=True)
    return ent
