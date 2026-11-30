from tkinter import Frame, Label, Entry, messagebox

from controllers.errores import ErrorAplicacion
from views import estilos as st
from views.vista_base import Vista


class PantallaCargaView(Vista):
    fondo = st.COLOR_GUINDA

    def mostrar(self):
        self.preparar()
        centro = Frame(self.ventana, bg=st.COLOR_GUINDA)
        centro.pack(expand=True)
        if self.app.logo_grande:
            Label(centro, image=self.app.logo_grande, bg=st.COLOR_GUINDA).pack(pady=15)
        Label(centro, text="CARNICERÍA S.G.", bg=st.COLOR_GUINDA, fg=st.COLOR_BLANCO,
              font=("Georgia", 24, "bold")).pack(pady=10)
        Label(centro, text="Cargando sistema, por favor espere...", bg=st.COLOR_GUINDA,
              fg="#F3E5AB", font=("Georgia", 11, "italic")).pack(pady=5)
        self.ventana.after(2500, self.app.ir_login)


class LoginView(Vista):
    def mostrar(self):
        self.preparar()
        Frame(self.ventana, bg=st.COLOR_GUINDA, height=45).pack(fill="x")
        st.titulo_principal(self.ventana)
        Label(self.ventana, text="INICIAR SESIÓN", bg=st.COLOR_CREMA, fg=st.COLOR_TEXTO,
              font=("Georgia", 12, "bold")).pack(pady=(5, 10))

        form = Frame(self.ventana, bg=st.COLOR_CREMA)
        form.pack()
        Label(form, text="Usuario:", bg=st.COLOR_CREMA, font=("Segoe UI", 10)).pack(anchor="w")
        self.ent_user = Entry(form, width=32, font=("Segoe UI", 10), relief="solid", bd=1)
        self.ent_user.pack(pady=(2, 10), ipady=2)
        self.ent_user.focus()
        Label(form, text="Contraseña:", bg=st.COLOR_CREMA, font=("Segoe UI", 10)).pack(anchor="w")
        self.ent_pass = Entry(form, width=32, font=("Segoe UI", 10), show="*", relief="solid", bd=1)
        self.ent_pass.pack(pady=(2, 15), ipady=2)
        self.ent_pass.bind("<Return>", lambda e: self.iniciar_sesion())

        st.boton(self.ventana, "Iniciar sesión", self.iniciar_sesion, ancho=16).pack(pady=4)
        st.boton(self.ventana, "Registrar", self.app.ir_registro, ancho=16).pack(pady=4)
        st.boton(self.ventana, "Salir", self.ventana.quit, ancho=16).pack(pady=4)

    def iniciar_sesion(self):
        try:
            self.app.auth.iniciar_sesion(self.ent_user.get(), self.ent_pass.get())
        except ErrorAplicacion as e:
            messagebox.showerror("Error de acceso", str(e))
            return
        self.app.ir_menu()


class RegistroView(Vista):
    def mostrar(self):
        self.preparar()
        Frame(self.ventana, bg=st.COLOR_GUINDA, height=45).pack(fill="x")
        st.titulo_principal(self.ventana)
        Label(self.ventana, text="REGISTRARSE:", bg=st.COLOR_CREMA, fg=st.COLOR_TEXTO,
              font=("Georgia", 12, "bold")).pack(pady=(5, 10))

        form = Frame(self.ventana, bg=st.COLOR_CREMA)
        form.pack()
        self.ent_user = self._campo(form, "Usuario:", False)
        self.ent_pass = self._campo(form, "Contraseña:", True)
        self.ent_pass2 = self._campo(form, "Confirmar contraseña:", True)
        self.ent_user.focus()

        st.boton(self.ventana, "Registrarse", self.registrar, ancho=16).pack(pady=4)
        st.boton(self.ventana, "Regresar", self.app.ir_login, ancho=16).pack(pady=4)

    @staticmethod
    def _campo(form, texto, oculto):
        Label(form, text=texto, bg=st.COLOR_CREMA, font=("Segoe UI", 10)).pack(anchor="w")
        ent = Entry(form, width=32, font=("Segoe UI", 10), show="*" if oculto else "", relief="solid", bd=1)
        ent.pack(pady=(2, 10), ipady=2)
        return ent

    def registrar(self):
        try:
            self.app.auth.registrar(self.ent_user.get(), self.ent_pass.get(), self.ent_pass2.get())
        except ErrorAplicacion as e:
            messagebox.showerror("Error", str(e))
            return
        messagebox.showinfo("Éxito", "Usuario registrado con éxito.")
        self.app.ir_login()
