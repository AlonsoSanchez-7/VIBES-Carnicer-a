import hashlib

from conexionBD import conexion, cursor


class Usuario:
    def __init__(self, nombre_usuario, contrasena, rol="cajero"):
        self._nombre_usuario = nombre_usuario
        self._contrasena = contrasena
        self._rol = rol

    @property
    def nombre_usuario(self):
        return self._nombre_usuario

    @nombre_usuario.setter
    def nombre_usuario(self, nombre_usuario):
        self._nombre_usuario = nombre_usuario

    @property
    def contrasena(self):
        return self._contrasena

    @contrasena.setter
    def contrasena(self, contrasena):
        self._contrasena = contrasena

    @property
    def rol(self):
        return self._rol

    @rol.setter
    def rol(self, rol):
        self._rol = rol

    @staticmethod
    def encriptar(texto):
        """Convierte un texto en su hash SHA2 de 256 bits (igual que SHA2 de MySQL)."""
        return hashlib.sha256(texto.encode("utf-8")).hexdigest()

    def insertar(self):
        try:
            cursor.execute(
                "insert into usuario values (null,%s,%s,"
                "(select id_rol from rol where nombre=%s))",
                (
                    self._nombre_usuario,
                    Usuario.encriptar(self._contrasena),
                    self._rol,
                ),
            )
            conexion.commit()
            return True
        except Exception:
            return False

    @staticmethod
    def existe(nombre_usuario):
        try:
            cursor.execute(
                "select id_usuario from usuario where nombre_usuario=%s",
                (nombre_usuario,),
            )
            return cursor.fetchone() is not None
        except Exception:
            return False

    @staticmethod
    def iniciar_sesion(nombre_usuario, contrasena):
        """Regresa (id_usuario, nombre_usuario, rol) o una lista vacía si falla."""
        try:
            cursor.execute(
                "select u.id_usuario, u.nombre_usuario, r.nombre "
                "from usuario u join rol r on r.id_rol=u.id_rol "
                "where u.nombre_usuario=%s and u.contrasena_hash=%s",
                (nombre_usuario, Usuario.encriptar(contrasena)),
            )
            registro = cursor.fetchone()
            return registro if registro is not None else []
        except Exception:
            return []

    @staticmethod
    def consultar(texto=""):
        try:
            cursor.execute(
                "select u.id_usuario, u.nombre_usuario, r.nombre "
                "from usuario u join rol r on r.id_rol=u.id_rol "
                "where u.nombre_usuario like %s order by u.nombre_usuario",
                ("%" + texto + "%",),
            )
            return cursor.fetchall()
        except Exception:
            return []

    @staticmethod
    def eliminar(id_usuario):
        try:
            cursor.execute("delete from usuario where id_usuario=%s", (id_usuario,))
            conexion.commit()
            return True
        except Exception:
            conexion.rollback()
            return False
