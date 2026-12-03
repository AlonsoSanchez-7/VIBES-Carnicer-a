import os
from tkinter import PhotoImage

import config
from views.corte_view import CorteView
from views.login_view import LoginView, PantallaCargaView, RegistroView
from views.menu_view import ClaveCorteView, MenuView
from views.producto_view import (
    AdministracionView, InventarioView, ModificarProductoView, ProductoView,
)
from views.venta_view import VentaView
from views.estilos import COLOR_CREMA


class Aplicacion:
    """Ventana principal: guarda los controladores y navega entre vistas."""

    def __init__(self, ventana, auth, productos, ventas, corte):
        self.ventana = ventana
        self.auth = auth
        self.productos = productos
        self.ventas = ventas
        self.corte = corte

        ventana.title("Carnicería S.G. - Sistema de Ventas e Inventario")
        ventana.geometry("900x740")
<<<<<<< HEAD
        ventana.resizable(False, False)
=======
        ventana.resizable(True, True)
>>>>>>> 19b6074b7a051560488b0c8cc06ebbd94e2ed51a
        ventana.configure(bg=COLOR_CREMA)

        self.logo_mini = None
        self.logo_grande = None
        self._cargar_logo()
        self.ir_carga()

    def _cargar_logo(self):
        if not os.path.exists(config.RUTA_LOGO):
            return
        try:
            self.logo_grande = PhotoImage(file=config.RUTA_LOGO)
            self.logo_mini = self.logo_grande.subsample(12, 12)
        except Exception:
            self.logo_mini = self.logo_grande = None

    # ---- navegación ----
    def ir_carga(self): PantallaCargaView(self).mostrar()
    def ir_login(self): LoginView(self).mostrar()
    def ir_registro(self): RegistroView(self).mostrar()
    def ir_menu(self): MenuView(self).mostrar()
    def ir_clave_corte(self): ClaveCorteView(self).mostrar()
    def ir_corte(self): CorteView(self).mostrar()
    def ir_productos(self): ProductoView(self).mostrar()
    def ir_inventario(self): InventarioView(self).mostrar()
    def ir_administracion(self): AdministracionView(self).mostrar()
    def ir_modificar(self, id_producto): ModificarProductoView(self, id_producto).mostrar()
    def ir_ventas(self): VentaView(self).mostrar()

    def cerrar_sesion(self):
        self.auth.cerrar_sesion()
        self.ir_login()
