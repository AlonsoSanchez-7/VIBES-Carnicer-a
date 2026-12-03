from controllers.errores import ErrorAplicacion, protegido
from models.conexion import ErrorIntegridad
from models.usuario import Usuario


class AuthController:
    """Sesión, inicio de sesión y registro de usuarios."""

    def __init__(self):
        self._usuario = None

    @property
    def usuario_actual(self):
        return self._usuario

    def es_admin(self):
        return self._usuario is not None and self._usuario.es_admin()

    def exigir_sesion(self):
        if self._usuario is None:
            raise ErrorAplicacion("Debes iniciar sesión.")

    def exigir_admin(self):
        if not self.es_admin():
            raise ErrorAplicacion("Solo un administrador puede realizar esta acción.")

    def texto_usuario(self):
        if not self._usuario:
            return ""
        return f"Usuario: {self._usuario.nombre} ({self._usuario.rol.upper()})"

    @protegido
    def iniciar_sesion(self, usuario, contrasena):
        usuario, contrasena = usuario.strip(), contrasena.strip()
        if not usuario or not contrasena:
            raise ErrorAplicacion("Introduce usuario y contraseña.")
        encontrado = Usuario.iniciar_sesion(usuario, contrasena)
        if not encontrado:
            raise ErrorAplicacion("Contraseña o usuario incorrectos.")
        self._usuario = encontrado

    def cerrar_sesion(self):
        self._usuario = None

    @protegido
    def registrar(self, usuario, contrasena, confirmacion):
        usuario, contrasena, confirmacion = usuario.strip(), contrasena.strip(), confirmacion.strip()
        if not usuario or not contrasena:
            raise ErrorAplicacion("Rellena todos los campos.")
        if len(usuario) < 3:
            raise ErrorAplicacion("El usuario debe tener al menos 3 caracteres.")
        if len(contrasena) < 4:
            raise ErrorAplicacion("La contraseña debe tener al menos 4 caracteres.")
        if contrasena != confirmacion:
            raise ErrorAplicacion("Las contraseñas no coinciden.")
        try:
            Usuario(usuario, usuario, contrasena, rol="empleado").insertar()
        except ErrorIntegridad:
            raise ErrorAplicacion("El usuario ya existe en la base de datos.")
