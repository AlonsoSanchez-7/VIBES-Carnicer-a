from datetime import date

from controladores.validaciones import (
    convertir_decimal,
    convertir_fecha,
    formatear_dinero,
    formatear_kilogramos,
    redondear,
)
from modelos.corte_caja import CorteCaja
from modelos.movimiento_caja import MovimientoCaja

DIAS_SEMANA = [
    "Lunes",
    "Martes",
    "Miércoles",
    "Jueves",
    "Viernes",
    "Sábado",
    "Domingo",
]


class CorteControlador:
    def generar_corte_controlador(self, tipo, avisar=True):
        """Calcula las métricas del corte diario o semanal de la fecha escrita."""
        fecha = convertir_fecha(self.fecha.get())
        if fecha is None:
            self.mostrar_error("Escriba la fecha así: AAAA-MM-DD.")
            return
        inicio, fin = CorteCaja.calcular_periodo(fecha, tipo)
        resumen = CorteCaja.resumen(inicio, fin)
        resumen["esperado"] = (
            resumen["efectivo"] + resumen["entradas"] - resumen["salidas"]
        )
        self.tipo_actual = tipo
        self.fecha_actual = fecha
        self.resumen_actual = resumen

        if tipo == "diario":
            self.periodo.set(f"Corte diario del {fecha}")
            ventas = CorteCaja.consultar_ventas_dia(fecha)
            filas = [
                (ticket, hora, f"{kg:.3f}", pago, formatear_dinero(total))
                for ticket, hora, kg, pago, total in ventas
            ]
        else:
            self.periodo.set(f"Corte semanal del {inicio} al {fin}")
            dias = CorteCaja.consultar_ventas_por_dia(inicio, fin)
            filas = [
                (
                    str(dia),
                    DIAS_SEMANA[dia.weekday()],
                    ventas,
                    f"{kg:.3f}",
                    formatear_dinero(total),
                )
                for dia, ventas, kg, total in dias
            ]
        self.mostrar_tabla(tipo, filas)

        self.valores["numero_ventas"].set(str(resumen["numero_ventas"]))
        self.valores["kilogramos"].set(formatear_kilogramos(resumen["kilogramos"]))
        self.valores["total_vendido"].set(formatear_dinero(resumen["total_vendido"]))
        if resumen["numero_ventas"] > 0:
            promedio = resumen["total_vendido"] / resumen["numero_ventas"]
        else:
            promedio = 0
        self.valores["ticket_promedio"].set(formatear_dinero(promedio))
        self.valores["producto_mas_vendido"].set(resumen["producto_mas_vendido"])
        self.valores["mermas"].set(formatear_kilogramos(resumen["mermas"]))
        self.valores["efectivo"].set(formatear_dinero(resumen["efectivo"]))
        self.valores["tarjeta"].set(formatear_dinero(resumen["tarjeta"]))
        self.valores["transferencia"].set(formatear_dinero(resumen["transferencia"]))
        self.valores["entradas"].set(formatear_dinero(resumen["entradas"]))
        self.valores["salidas"].set(formatear_dinero(resumen["salidas"]))
        self.valores["esperado"].set(formatear_dinero(resumen["esperado"]))

        self.activar_caja(tipo == "diario" and fecha == date.today())
        CorteControlador.calcular_diferencia_controlador(self)
        sin_movimientos = (
            resumen["numero_ventas"] == 0
            and resumen["entradas"] == 0
            and resumen["salidas"] == 0
        )
        if avisar and sin_movimientos:
            self.mostrar_aviso("No hay movimientos para realizar el corte.")

    def calcular_diferencia_controlador(self, evento=None):
        """Diferencia = efectivo contado - efectivo esperado en caja."""
        contado = convertir_decimal(self.efectivo_contado.get())
        if contado is None:
            self.etiqueta_diferencia.config(text="Diferencia: --", fg="black")
            return
        diferencia = contado - self.resumen_actual["esperado"]
        if diferencia == 0:
            texto, color = "Caja cuadrada: $0.00", "#2E7D32"
        elif diferencia > 0:
            texto, color = f"Sobrante: {formatear_dinero(diferencia)}", "#1F4E8C"
        else:
            texto, color = f"Faltante: {formatear_dinero(-diferencia)}", "#B00020"
        self.etiqueta_diferencia.config(text=texto, fg=color)

    def guardar_corte_controlador(self):
        resumen = self.resumen_actual
        if self.tipo_actual != "diario" or self.fecha_actual != date.today():
            self.mostrar_error("Solo se guarda el corte diario de hoy.")
            return
        if (
            resumen["numero_ventas"] == 0
            and resumen["entradas"] == 0
            and resumen["salidas"] == 0
        ):
            self.mostrar_error("No hay movimientos para realizar el corte.")
            return
        contado = convertir_decimal(self.efectivo_contado.get())
        if contado is None or contado < 0:
            self.mostrar_error("Escriba el efectivo contado en caja (cero o mayor).")
            return
        if CorteCaja.existe_corte(date.today()):
            self.mostrar_error("El corte de hoy ya fue guardado.")
            return
        if not self.confirmacion("¿Guardar el corte diario de hoy?"):
            return
        corte1 = CorteCaja(self.aplicacion.usuario_actual[0], redondear(contado, 2))
        respuesta = corte1.insertar()
        self.respuesta_sql(respuesta)
        if respuesta:
            if self.terminar_jornada:
                self.mostrar_aviso("Jornada terminada. ¡Hasta mañana!")
                self.aplicacion.salir()
            else:
                CorteControlador.generar_corte_controlador(self, "diario", False)
        del corte1

    def registrar_movimiento_controlador(self):
        monto = convertir_decimal(self.monto_movimiento.get())
        concepto = self.concepto_movimiento.get().strip()
        if concepto == "" or len(concepto) > 150:
            self.mostrar_error("Escriba el concepto (máximo 150 letras).")
            return
        if monto is None or monto <= 0:
            self.mostrar_error("El monto debe ser un número mayor que cero.")
            return
        movimiento1 = MovimientoCaja(
            self.aplicacion.usuario_actual[0],
            self.tipo_movimiento.get(),
            concepto,
            redondear(monto, 2),
        )
        respuesta = movimiento1.insertar()
        self.respuesta_sql(respuesta)
        if respuesta:
            self.ventana_movimiento.destroy()
            CorteControlador.generar_corte_controlador(self, "diario", False)
        del movimiento1
