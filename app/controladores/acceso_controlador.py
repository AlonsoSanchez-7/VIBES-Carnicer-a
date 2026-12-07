from modelos.usuario import Usuario

LARGO_MINIMO_CONTRASENA = 10
LARGO_MAXIMO_CONTRASENA = 20


class AccesoControlador:
    def iniciar_sesion_controlador(self):
        nombre_usuario = self.usuario.get().strip()
        contrasena = self.contrasena.get()
        if nombre_usuario == "" or contrasena == "":
            self.mostrar_error("Escriba el usuario y la contraseña.")
            return
        datos = Usuario.iniciar_sesion(nombre_usuario, contrasena)
        if len(datos) > 0:
            self.aplicacion.usuario_actual = datos
            self.aplicacion.alertas_mostradas = False
            self.aplicacion.mostrar_menu()
        else:
            self.mostrar_error("Usuario o contraseña incorrecta. Inténtalo de nuevo.")
            self.contrasena.delete(0, "end")

    def registrar_usuario_controlador(self):
        nombre_usuario = self.usuario.get().strip()
        contrasena = self.contrasena.get()
        confirmar = self.confirmar.get()
        if nombre_usuario == "" or contrasena == "" or confirmar == "":
            self.mostrar_error("Todos los campos son obligatorios.")
        elif len(nombre_usuario) > 40:
            self.mostrar_error("El usuario puede tener máximo 40 caracteres.")
        elif not (
            LARGO_MINIMO_CONTRASENA <= len(contrasena) <= LARGO_MAXIMO_CONTRASENA
        ):
            self.mostrar_error(
                "La contraseña debe tener entre 10 y 20 caracteres."
            )
        elif contrasena != confirmar:
            self.mostrar_error("Las contraseñas no coinciden.")
        elif Usuario.existe(nombre_usuario):
            self.mostrar_error("Ese usuario ya existe. Elija otro nombre.")
        else:
            usuario1 = Usuario(nombre_usuario, contrasena)
            respuesta = usuario1.insertar()
            self.respuesta_sql(respuesta)
            if respuesta:
                self.aplicacion.mostrar_inicio_sesion()
            del usuario1
