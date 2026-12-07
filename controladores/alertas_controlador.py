from modelos.lote import Lote
from modelos.producto import Producto


class AlertasControlador:
    def obtener_alertas_controlador(self):
        """Regresa los avisos de inventario como lista de (valores, color).

        El color puede ser: "caducado", "por_caducar" o "stock_bajo".
        """
        avisos = []
        for nombre, kilogramos, fecha, dias in Lote.consultar_alertas():
            if dias < 0:
                estado = f"CADUCADO hace {-dias} día(s)"
                color = "caducado"
            elif dias == 0:
                estado = "Caduca HOY"
                color = "por_caducar"
            else:
                estado = f"Caduca en {dias} día(s)"
                color = "por_caducar"
            avisos.append(((nombre, f"{kilogramos:.3f}", str(fecha), estado), color))
        for nombre, stock, minimo in Producto.consultar_stock_bajo():
            estado = f"Stock bajo (mínimo {minimo:.3f} kg)"
            avisos.append(((nombre, f"{stock:.3f}", "", estado), "stock_bajo"))
        return avisos
