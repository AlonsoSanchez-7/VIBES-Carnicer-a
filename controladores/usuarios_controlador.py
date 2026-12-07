from modelos.usuario import Usuario


class UsuariosControlador:
    def consultar_usuarios_controlador(self):
        filas = Usuario.consultar(self.buscador.get().strip())
        self.mostrar_lista_usuarios(filas)

    def eliminar_usuario_controlador(self, id_usuario, nombre_usuario):
        if id_usuario == self.aplicacion.usuario_actual[0]:
            self.mostrar_error("No puede eliminar el usuario con el que inició sesión.")
            return
        if not self.confirmacion(
            f"¿Eliminar al usuario {nombre_usuario}?\nEsta acción no se puede deshacer."
        ):
            return
        respuesta = Usuario.eliminar(id_usuario)
        if not respuesta:
            self.mostrar_error(
                "No se pudo eliminar. Si el usuario ya tiene ventas registradas, "
                "su historial se conserva."
            )
            return
        self.respuesta_sql(respuesta)
        self.mostrar()
