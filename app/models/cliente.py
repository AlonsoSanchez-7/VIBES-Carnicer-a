from models.conexion import ejecutar, consultar


class Cliente:
    def __init__(self, nombre, telefono="", id_cliente=None):
        self._id_cliente = id_cliente
        self._nombre = nombre
        self._telefono = telefono

    @property
    def id_cliente(self):
        return self._id_cliente

    @id_cliente.setter
    def id_cliente(self, valor):
        self._id_cliente = valor

    @property
    def nombre(self):
        return self._nombre

    @nombre.setter
    def nombre(self, valor):
        self._nombre = valor

    @property
    def telefono(self):
        return self._telefono

    @telefono.setter
    def telefono(self, valor):
        self._telefono = valor

    def registrar(self):
        self._id_cliente = ejecutar(
            "INSERT INTO cliente (nombre, telefono) VALUES (%s, %s)",
            (self._nombre, self._telefono),
        )
        return True

    @staticmethod
    def consultar():
        return consultar("SELECT * FROM cliente")

    @staticmethod
    def buscar(id_cliente):
        return consultar("SELECT * FROM cliente WHERE id_cliente=%s", (id_cliente,))
