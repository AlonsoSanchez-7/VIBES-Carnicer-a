"""Acceso a MySQL. Solo los modelos importan este módulo."""
from contextlib import contextmanager

import mysql.connector
from mysql.connector import Error, IntegrityError

import config


class ErrorBD(Exception):
    """Fallo de base de datos (conexión, consulta, etc.)."""


class ErrorIntegridad(ErrorBD):
    """Violación de restricciones (duplicados, llaves foráneas)."""


_conexion = None


def _obtener_conexion():
    """Devuelve una conexión viva; reconecta si se perdió."""
    global _conexion
    try:
        if _conexion is None or not _conexion.is_connected():
            _conexion = mysql.connector.connect(**config.BD)
        return _conexion
    except Error as e:
        _conexion = None
        raise ErrorBD(f"No fue posible conectar con la BD: {e}") from e


@contextmanager
def transaccion():
    """Cursor dentro de una transacción: commit al salir, rollback si falla."""
    con = _obtener_conexion()
    cur = con.cursor()
    try:
        yield cur
        con.commit()
    except IntegrityError as e:
        con.rollback()
        raise ErrorIntegridad(str(e)) from e
    except Error as e:
        con.rollback()
        raise ErrorBD(str(e)) from e
    except Exception:
        con.rollback()
        raise
    finally:
        cur.close()


def ejecutar(sql, params=()):
    """INSERT/UPDATE/DELETE de una sentencia. Devuelve lastrowid."""
    with transaccion() as cur:
        cur.execute(sql, params)
        return cur.lastrowid


def consultar(sql, params=()):
    """SELECT. Devuelve la lista de filas."""
    con = _obtener_conexion()
    cur = con.cursor()
    try:
        cur.execute(sql, params)
        filas = cur.fetchall()
        con.commit()  # cierra la lectura para ver siempre datos frescos
        return filas
    except Error as e:
        raise ErrorBD(str(e)) from e
    finally:
        cur.close()
