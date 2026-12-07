import os
from tkinter import Tk, PhotoImage, TclError, messagebox

from conexionBD import conexion
from vistas import estilos
from vistas.acceso_vista import AccesoVista
from vistas.administracion_vista import AdministracionVista
from vistas.corte_vista import CorteVista
from vistas.menu_vista import MenuVista
from vistas.productos_vista import ProductosVista
from vistas.usuarios_vista import UsuariosVista
from vistas.ventas_vista import VentasVista


class Aplicacion:
    """Ventana principal: guarda al usuario que inició sesión y cambia de pantalla."""

    def __init__(self, ventana):
        self.ventana = ventana
        self.ventana.title("Carnicería S.G. - Ventas e inventario")
        self.ventana.geometry("920x720")
        self.ventana.minsize(860, 640)  # se puede agrandar y maximizar
        self.ventana.configure(bg=estilos.COLOR_FONDO)
        estilos.configurar_estilos()

        self.logo_grande = self.cargar_imagen("logo.png")
        self.logo_pequeno = self.cargar_imagen("logo_pequeno.png")
        self.usuario_actual = None  # (id_usuario, nombre_usuario, rol)
        self.alertas_mostradas = False

        self.acceso_vista = AccesoVista(ventana, self)
        self.menu_vista = MenuVista(ventana, self)
        self.productos_vista = ProductosVista(ventana, self)
        self.administracion_vista = AdministracionVista(ventana, self)
        self.usuarios_vista = UsuariosVista(ventana, self)
        self.ventas_vista = VentasVista(ventana, self)
        self.corte_vista = CorteVista(ventana, self)
        self.acceso_vista.mostrar_inicio()

    def cargar_imagen(self, nombre):
        ruta = os.path.join(os.path.dirname(__file__), "imagenes", nombre)
        try:
            return PhotoImage(file=ruta)
        except TclError:
            return None

    # .... Cambio de pantallas ....

    def mostrar_inicio_sesion(self):
        self.acceso_vista.mostrar_inicio_sesion()

    def mostrar_registro(self):
        self.acceso_vista.mostrar_registro()

    def mostrar_menu(self):
        self.menu_vista.mostrar()

    def mostrar_productos(self):
        self.productos_vista.mostrar()

    def mostrar_ventas(self):
        self.ventas_vista.mostrar()

    def mostrar_administracion(self):
        self.administracion_vista.mostrar()

    def es_administrador(self):
        return (
            self.usuario_actual is not None
            and self.usuario_actual[2] == "administrador"
        )

    def ir_a(self, destino):
        """Administración, Corte y Usuarios son solo para el rol administrador."""
        if not self.es_administrador():
            messagebox.showerror(
                title=":: Acceso no permitido ::",
                message="Esta sección es solo para el administrador.",
            )
            return
        if destino == "administracion":
            self.administracion_vista.mostrar()
        elif destino == "corte":
            self.corte_vista.mostrar("diario")
        elif destino == "usuarios":
            self.usuarios_vista.mostrar()

    # .... Fin de la jornada ....

    def preguntar_salida(self):
        respuesta = messagebox.askyesnocancel(
            title=":: Terminar jornada ::",
            message="¿Desea terminar la jornada?\n\n"
            "Sí: se muestra el corte diario.\n"
            "No: solo se cierra la sesión.\n"
            "Cancelar: volver al menú.",
        )
        if respuesta is True:
            self.corte_vista.mostrar("diario", True)
        elif respuesta is False:
            self.usuario_actual = None
            self.mostrar_inicio_sesion()

    def salir(self):
        self.ventana.destroy()


if __name__ == "__main__":
    ventana = Tk()
    if conexion is None:
        messagebox.showerror(
            title=":: Sin conexión ::",
            message="No fue posible conectarse con la base de datos.\n"
            "Revise que MySQL esté encendido y que exista bd_carniceria.",
        )
        ventana.destroy()
    else:
        app = Aplicacion(ventana)
        ventana.mainloop()
