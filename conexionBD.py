import mysql.connector

try:
    conexion = mysql.connector.connect(
        host='127.0.0.1',
        user='root',
        password='',
        database='bd_carniceria'
    )
    cursor = conexion.cursor(buffered=True)
except Exception:
    conexion = None
    cursor = None
    print("...¡Por el momento no es posible conectarse con la BD, "
          "... intentelo mas tarde ...")
