"""Punto de entrada: ensambla modelos, controladores y vistas (MVC)."""
from tkinter import Tk

from controllers.auth_controller import AuthController
from controllers.corte_controller import CorteController
from controllers.producto_controller import ProductoController
from controllers.venta_controller import VentaController
from views.app import Aplicacion


def main():
    ventana = Tk()
    auth = AuthController()
    Aplicacion(
        ventana,
        auth=auth,
        productos=ProductoController(auth),
        ventas=VentaController(auth),
        corte=CorteController(auth),
    )
    ventana.mainloop()


if __name__ == "__main__":
    main()
