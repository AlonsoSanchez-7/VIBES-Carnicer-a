import hashlib
import hmac
import os

from models.conexion import ejecutar, consultar

ITERACIONES = 100_000


def hashear_contrasena(contrasena, sal=None):
    sal = sal or os.urandom(16).hex()
    h = hashlib.pbkdf2_hmac("sha256", contrasena.encode(), bytes.fromhex(sal), ITERACIONES).hex()
    return f"pbkdf2${sal}${h}"


def verificar_contrasena(contrasena, guardada):
    if not guardada.startswith("pbkdf2$"):
        # Compatibilidad con bases antiguas (texto plano)
        return hmac.compare_digest(contrasena, guardada)
    _, sal, _ = guardada.split("$")
    return hmac.compare_digest(hashear_contrasena(contrasena, sal), guardada)


class Usuario:
    def __init__(self, nombre, usuario, contrasena, rol="empleado", id_usuario=None):
        self._id_usuario = id_usuario
        self._nombre = nombre
        self._usuario = usuario
        self._contrasena = contrasena
        self._rol = rol

    @property
    def id_usuario(self):
        return self._id_usuario

    @id_usuario.setter
    def id_usuario(self, valor):
        self._id_usuario = valor

    @property
    def nombre(self):
        return self._nombre

    @nombre.setter
    def nombre(self, valor):
        self._nombre = valor

    @property
    def usuario(self):
        return self._usuario

    @usuario.setter
    def usuario(self, valor):
        self._usuario = valor

    @property
    def contrasena(self):
        return self._contrasena

    @contrasena.setter
    def contrasena(self, valor):
        self._contrasena = valor

    @property
    def rol(self):
        return self._rol

    @rol.setter
    def rol(self, valor):
        self._rol = valor

    def es_admin(self):
        return self._rol.lower() == "admin"

    def insertar(self):
        """Lanza ErrorIntegridad si el usuario ya existe."""
        self._id_usuario = ejecutar(
            "INSERT INTO usuario (nombre, usuario, contrasena, rol) VALUES (%s, %s, %s, %s)",
            (self._nombre, self._usuario, hashear_contrasena(self._contrasena), self._rol),
        )
        return True

    def actualizar(self, id_usuario=None):
        id_usuario = id_usuario or self._id_usuario
        ejecutar(
            "UPDATE usuario SET nombre=%s, usuario=%s, contrasena=%s, rol=%s WHERE id_usuario=%s",
            (self._nombre, self._usuario, hashear_contrasena(self._contrasena), self._rol, id_usuario),
        )
        return True

    @staticmethod
    def eliminar(id_usuario):
        ejecutar("DELETE FROM usuario WHERE id_usuario=%s", (id_usuario,))
        return True

    @staticmethod
    def consultar():
        return consultar("SELECT id_usuario, nombre, usuario, rol FROM usuario")

    @staticmethod
    def buscar(id_usuario):
        return consultar(
            "SELECT id_usuario, nombre, usuario, rol FROM usuario WHERE id_usuario=%s", (id_usuario,)
        )

    @staticmethod
    def iniciar_sesion(usuario, contrasena):
        """Devuelve un Usuario o None si las credenciales no son válidas."""
        filas = consultar(
            "SELECT id_usuario, nombre, usuario, contrasena, rol FROM usuario WHERE usuario=%s",
            (usuario,),
        )
        if not filas:
            return None
        id_u, nombre, user, guardada, rol = filas[0]
        if not verificar_contrasena(contrasena, guardada):
            return None
        if not guardada.startswith("pbkdf2$"):  # migra contraseñas antiguas
            ejecutar(
                "UPDATE usuario SET contrasena=%s WHERE id_usuario=%s",
                (hashear_contrasena(contrasena), id_u),
            )
        return Usuario(nombre, user, "", rol, id_usuario=id_u)
