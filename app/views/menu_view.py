from tkinter import Frame, Label, Entry, END, messagebox

from controllers.errores import ErrorAplicacion
from views import estilos as st
from views.vista_base import Vista


class MenuView(Vista):
    fondo = st.COLOR_BLANCO

    def mostrar(self):
        self.preparar()
        st.barra_superior(self.app)
        st.titulo_principal(self.ventana, fondo=st.COLOR_BLANCO)

        cont = Frame(self.ventana, bg=st.COLOR_BLANCO)
        cont.pack(pady=12)
        opciones = []
        if self.app.auth.es_admin():
            opciones.append(("Administracion", self.app.ir_administracion))
        opciones += [
            ("Productos", self.app.ir_productos),
            ("Inventario", self.app.ir_inventario),
            ("Corte", self.app.ir_clave_corte),
            ("Ventas", self.app.ir_ventas),
        ]
        for texto, comando in opciones:
            st.boton(cont, texto, comando, ancho=28, fuente=("Georgia", 13)).pack(pady=6, ipady=3)
        st.boton(self.ventana, "Salir", self.app.cerrar_sesion, ancho=14, fuente=("Georgia", 9)).pack(pady=10)


class ClaveCorteView(Vista):
    def mostrar(self):
        self.preparar()
        Frame(self.ventana, bg=st.COLOR_GUINDA, height=45).pack(fill="x")
        Label(self.ventana, text="", bg=st.COLOR_CREMA).pack(pady=30)
        linea = "-" * 56
        Label(self.ventana, text=linea, bg=st.COLOR_CREMA, font=("Consolas", 11, "bold")).pack(pady=4)
        Label(self.ventana, text="Por favor introduce la contraseña", bg=st.COLOR_CREMA,
              fg=st.COLOR_TEXTO, font=("Georgia", 16)).pack(pady=10)
        Label(self.ventana, text=linea, bg=st.COLOR_CREMA, font=("Consolas", 11, "bold")).pack(pady=4)

        self.ent_clave = Entry(self.ventana, width=28, font=("Segoe UI", 12), show="*",
                               justify="center", relief="solid", bd=1)
        self.ent_clave.pack(pady=(25, 20), ipady=4)
        self.ent_clave.focus()
        self.ent_clave.bind("<Return>", lambda e: self.confirmar())

        st.boton(self.ventana, "Confirmar", self.confirmar, ancho=15).pack(pady=6)
        st.boton(self.ventana, "Regresar", self.app.ir_menu, ancho=15).pack(pady=6)
        Frame(self.ventana, bg=st.COLOR_GUINDA, height=45).pack(side="bottom", fill="x")

    def confirmar(self):
        try:
            self.app.corte.validar_clave(self.ent_clave.get())
        except ErrorAplicacion as e:
            messagebox.showerror("Acceso Denegado", str(e))
            self.ent_clave.delete(0, END)
            return
        self.app.ir_corte()
