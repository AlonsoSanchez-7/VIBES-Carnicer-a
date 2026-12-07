from tkinter import Entry, Frame, Label

from controladores.acceso_controlador import AccesoControlador
from vistas import estilos
from vistas.vista_base import VistaBase


class AccesoVista(VistaBase):
    """Pantalla inicial, iniciar sesión y registrarse."""

    def mostrar_inicio(self):
        self.borrar_pantalla()
        if self.aplicacion.logo_grande is not None:
            Label(
                self.ventana, image=self.aplicacion.logo_grande, bg=estilos.COLOR_FONDO
            ).place(relx=0.5, rely=0.5, anchor="center")
        else:
            Label(
                self.ventana,
                text="CARNICERIA S.G.",
                font=estilos.FUENTE_MARCA,
                bg=estilos.COLOR_FONDO,
            ).place(relx=0.5, rely=0.5, anchor="center")
        self.ventana.after(2000, self.aplicacion.mostrar_inicio_sesion)

    def crear_campo(self, padre, texto, oculto=False):
        self.crear_etiqueta(padre, texto).pack(anchor="w", pady=(8, 0))
        campo = Entry(
            padre, width=32, font=estilos.FUENTE_TEXTO, show="*" if oculto else ""
        )
        campo.pack()
        return campo

    def mostrar_inicio_sesion(self):
        self.borrar_pantalla()
        self.crear_encabezado(comando_menu=None, mostrar_usuario=False)
        contenido = Frame(self.ventana, bg=estilos.COLOR_FONDO)
        contenido.pack(expand=True)
        self.crear_marca(contenido)
        formulario = Frame(contenido, bg=estilos.COLOR_FONDO)
        formulario.pack(pady=10)
        self.crear_etiqueta(formulario, "INICIAR SESIÓN", True).pack(anchor="w")
        self.usuario = self.crear_campo(formulario, "Usuario:")
        self.usuario.focus()
        self.contrasena = self.crear_campo(formulario, "Contraseña:", True)
        self.contrasena.bind(
            "<Return>", lambda e: AccesoControlador.iniciar_sesion_controlador(self)
        )
        botones = Frame(formulario, bg=estilos.COLOR_FONDO)
        botones.pack(pady=14)
        self.crear_boton(
            botones,
            "Iniciar sesión",
            lambda: AccesoControlador.iniciar_sesion_controlador(self),
        ).pack(pady=4)
        self.crear_boton(botones, "Registrar", self.aplicacion.mostrar_registro).pack(
            pady=4
        )
        self.crear_boton(botones, "Salir", self.aplicacion.salir).pack(pady=4)

    def mostrar_registro(self):
        self.borrar_pantalla()
        self.crear_encabezado(comando_menu=None, mostrar_usuario=False)
        contenido = Frame(self.ventana, bg=estilos.COLOR_FONDO)
        contenido.pack(expand=True)
        self.crear_marca(contenido)
        formulario = Frame(contenido, bg=estilos.COLOR_FONDO)
        formulario.pack(pady=10)
        self.crear_etiqueta(formulario, "REGISTRARSE:", True).pack(anchor="w")
        self.usuario = self.crear_campo(formulario, "*Usuario:")
        self.usuario.focus()
        self.contrasena = self.crear_campo(
            formulario, "*Contraseña (de 10 a 20 caracteres):", True
        )
        self.confirmar = self.crear_campo(formulario, "*Confirmar contraseña:", True)
        self.confirmar.bind(
            "<Return>", lambda e: AccesoControlador.registrar_usuario_controlador(self)
        )
        botones = Frame(formulario, bg=estilos.COLOR_FONDO)
        botones.pack(pady=14)
        self.crear_boton(
            botones,
            "Registrarse",
            lambda: AccesoControlador.registrar_usuario_controlador(self),
        ).pack(pady=4)
        self.crear_boton(
            botones, "Regresar", self.aplicacion.mostrar_inicio_sesion
        ).pack(pady=4)
