from tkinter import Entry, Frame, Label

from controladores.usuarios_controlador import UsuariosControlador
from vistas import estilos
from vistas.vista_base import VistaBase


class UsuariosVista(VistaBase):
    """Lista de usuarios registrados, con opción para eliminarlos."""

    def mostrar(self):
        self.borrar_pantalla()
        self.crear_encabezado()
        self.crear_titulo("USUARIOS")
        barra = Frame(self.ventana, bg=estilos.COLOR_FONDO)
        barra.pack(padx=60, fill="x")
        self.crear_boton(
            barra,
            "Buscar",
            lambda: UsuariosControlador.consultar_usuarios_controlador(self),
            8,
        ).pack(side="left")
        self.buscador = Entry(barra, font=estilos.FUENTE_TEXTO)
        self.buscador.pack(side="left", fill="x", expand=True, padx=6)
        self.buscador.bind(
            "<KeyRelease>",
            lambda e: UsuariosControlador.consultar_usuarios_controlador(self),
        )
        self.zona_lista = self.crear_zona_desplazable(380)
        self.crear_boton(
            self.ventana, "Regresar", self.aplicacion.mostrar_administracion
        ).pack(pady=12)
        UsuariosControlador.consultar_usuarios_controlador(self)

    def mostrar_lista_usuarios(self, filas):
        for widget in self.zona_lista.winfo_children():
            widget.destroy()
        for numero, (id_usuario, nombre_usuario, rol) in enumerate(filas):
            fondo = estilos.COLOR_FILA_GRIS if numero % 2 == 0 else estilos.COLOR_FONDO
            renglon = Frame(self.zona_lista, bg=fondo)
            renglon.pack(fill="x")
            Label(
                renglon, text=f"{nombre_usuario}   ({rol})", bg=fondo,
                fg=estilos.COLOR_TEXTO, font=estilos.FUENTE_TEXTO, anchor="w",
            ).pack(side="left", padx=8, pady=5)
            self.crear_boton(
                renglon,
                "Eliminar",
                lambda id_usuario=id_usuario, nombre=nombre_usuario: (
                    UsuariosControlador.eliminar_usuario_controlador(
                        self, id_usuario, nombre
                    )
                ),
                10,
            ).pack(side="right", padx=6, pady=3)
