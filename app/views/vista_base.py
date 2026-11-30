from views.estilos import COLOR_CREMA


class Vista:
    """Clase base: cada pantalla implementa mostrar()."""

    fondo = COLOR_CREMA

    def __init__(self, app):
        self.app = app
        self.ventana = app.ventana

    def preparar(self):
        for w in self.ventana.winfo_children():
            w.destroy()
        self.ventana.configure(bg=self.fondo)

    def mostrar(self):
        raise NotImplementedError
