from datetime import date
from tkinter import Entry, Frame, Label, StringVar, Toplevel, ttk

from controladores.corte_controlador import CorteControlador
from vistas import estilos
from vistas.vista_base import VistaBase

METRICAS_IZQUIERDA = [
    ("numero_ventas", "Número de ventas:"),
    ("kilogramos", "Kilogramos vendidos:"),
    ("total_vendido", "Total vendido:"),
    ("ticket_promedio", "Ticket promedio:"),
    ("producto_mas_vendido", "Producto más vendido:"),
    ("mermas", "Mermas (kg perdidos):"),
]
METRICAS_DERECHA = [
    ("efectivo", "Ventas en efectivo:"),
    ("tarjeta", "Ventas con tarjeta:"),
    ("transferencia", "Ventas por transferencia:"),
    ("entradas", "Entradas de caja:"),
    ("salidas", "Salidas de caja:"),
    ("esperado", "Efectivo esperado en caja:"),
]
COLUMNAS_DIARIO = ("Ticket", "Hora", "Kilogramos", "Forma de pago", "Total")
COLUMNAS_SEMANAL = ("Fecha", "Día", "Ventas", "Kilogramos vendidos", "Total vendido")


class CorteVista(VistaBase):
    """Corte diario y corte semanal con las métricas de la caja."""

    def mostrar(self, tipo="diario", terminar_jornada=False):
        self.terminar_jornada = terminar_jornada
        self.borrar_pantalla()
        self.crear_encabezado(comando_menu=None if terminar_jornada else "menu")
        self.crear_titulo("CORTE DE LA JORNADA" if terminar_jornada else "CORTE")

        barra = Frame(self.ventana, bg=estilos.COLOR_FONDO)
        barra.pack(pady=4)
        self.crear_etiqueta(barra, "Fecha (AAAA-MM-DD):").pack(side="left", padx=4)
        self.fecha = Entry(barra, width=12, font=estilos.FUENTE_TEXTO)
        self.fecha.insert(0, str(date.today()))
        self.fecha.pack(side="left", padx=4)
        self.boton_diario = self.crear_boton(
            barra,
            "Corte diario",
            lambda: CorteControlador.generar_corte_controlador(self, "diario"),
            16,
        )
        self.boton_diario.pack(side="left", padx=8)
        self.boton_semanal = self.crear_boton(
            barra,
            "Corte semanal",
            lambda: CorteControlador.generar_corte_controlador(self, "semanal"),
            16,
        )
        self.boton_semanal.pack(side="left", padx=8)

        self.periodo = StringVar()
        etiqueta_periodo = self.crear_etiqueta(self.ventana, "", True)
        etiqueta_periodo.config(textvariable=self.periodo)
        etiqueta_periodo.pack(pady=4)

        self.crear_panel_metricas()

        self.tabla = self.crear_tabla(
            self.ventana, COLUMNAS_DIARIO, (120, 120, 160, 180, 160), 5
        )

        caja = Frame(self.ventana, bg=estilos.COLOR_FONDO)
        caja.pack(pady=4)
        self.crear_etiqueta(caja, "Efectivo contado en caja ($):").pack(
            side="left", padx=4
        )
        self.efectivo_contado = Entry(caja, width=12, font=estilos.FUENTE_TEXTO)
        self.efectivo_contado.pack(side="left", padx=4)
        self.efectivo_contado.bind(
            "<KeyRelease>",
            lambda e: CorteControlador.calcular_diferencia_controlador(self),
        )
        self.etiqueta_diferencia = Label(
            caja,
            text="Diferencia: --",
            bg=estilos.COLOR_FONDO,
            font=estilos.FUENTE_NEGRITA,
        )
        self.etiqueta_diferencia.pack(side="left", padx=14)
        self.boton_movimiento = self.crear_boton(
            caja, "Registrar movimiento de caja", self.abrir_movimiento, 26
        )
        self.boton_movimiento.pack(side="left", padx=6)
        self.boton_guardar = self.crear_boton(
            caja,
            "Guardar corte",
            lambda: CorteControlador.guardar_corte_controlador(self),
            14,
        )
        self.boton_guardar.pack(side="left", padx=6)

        if not self.aplicacion.es_administrador():
            # El cajero solo puede cerrar el corte diario de hoy
            self.fecha.config(state="readonly")
            self.boton_diario.config(state="disabled")
            self.boton_semanal.config(state="disabled")

        texto = "Cancelar" if terminar_jornada else "Regresar"
        self.crear_boton(self.ventana, texto, self.aplicacion.mostrar_menu).pack(pady=8)
        CorteControlador.generar_corte_controlador(self, tipo, False)

    def crear_panel_metricas(self):
        panel = Frame(
            self.ventana,
            bg=estilos.COLOR_FONDO,
            highlightbackground="gray",
            highlightthickness=1,
        )
        panel.pack(padx=40, pady=4, fill="x")
        panel.columnconfigure(1, weight=1)
        panel.columnconfigure(3, weight=1)
        self.valores = {}
        for columna, metricas in ((0, METRICAS_IZQUIERDA), (2, METRICAS_DERECHA)):
            for fila, (clave, texto) in enumerate(metricas):
                self.crear_etiqueta(panel, texto).grid(
                    row=fila, column=columna, sticky="w", padx=(12, 4), pady=1
                )
                self.valores[clave] = StringVar()
                Label(
                    panel,
                    textvariable=self.valores[clave],
                    bg=estilos.COLOR_FONDO,
                    fg=estilos.COLOR_TEXTO,
                    font=estilos.FUENTE_NEGRITA,
                ).grid(row=fila, column=columna + 1, sticky="w", padx=4, pady=1)

    def mostrar_tabla(self, tipo, filas):
        columnas = COLUMNAS_DIARIO if tipo == "diario" else COLUMNAS_SEMANAL
        self.tabla["columns"] = columnas
        for columna in columnas:
            self.tabla.heading(columna, text=columna)
            self.tabla.column(columna, width=140, anchor="center")
        self.llenar_tabla(self.tabla, filas)

    def activar_caja(self, activo):
        estado = "normal" if activo else "disabled"
        self.efectivo_contado.config(state=estado)
        self.boton_movimiento.config(state=estado)
        self.boton_guardar.config(state=estado)

    def abrir_movimiento(self):
        self.ventana_movimiento = Toplevel(self.ventana)
        self.ventana_movimiento.title(":: Movimiento de caja ::")
        self.ventana_movimiento.configure(bg=estilos.COLOR_FONDO)
        self.ventana_movimiento.resizable(False, False)
        self.ventana_movimiento.transient(self.ventana)
        etiquetas = ("*Tipo:", "*Concepto:", "*Monto ($):")
        for fila, texto in enumerate(etiquetas):
            self.crear_etiqueta(self.ventana_movimiento, texto).grid(
                row=fila, column=0, padx=10, pady=8, sticky="e"
            )
        self.tipo_movimiento = ttk.Combobox(
            self.ventana_movimiento, values=("Entrada", "Salida"), state="readonly",
            font=estilos.FUENTE_TEXTO,
        )
        self.tipo_movimiento.set("Entrada")
        self.tipo_movimiento.grid(row=0, column=1, padx=10, pady=8, sticky="w")
        self.concepto_movimiento = Entry(
            self.ventana_movimiento, width=34, font=estilos.FUENTE_TEXTO
        )
        self.concepto_movimiento.grid(row=1, column=1, padx=10, pady=8)
        self.monto_movimiento = Entry(
            self.ventana_movimiento, font=estilos.FUENTE_TEXTO
        )
        self.monto_movimiento.grid(row=2, column=1, padx=10, pady=8, sticky="w")
        self.crear_etiqueta(
            self.ventana_movimiento,
            "Ejemplos: fondo inicial (entrada), gasto de bolsas (salida).",
        ).grid(row=3, column=0, columnspan=2, padx=10)
        botones = Frame(self.ventana_movimiento, bg=estilos.COLOR_FONDO)
        botones.grid(row=4, column=0, columnspan=2, pady=10)
        self.crear_boton(
            botones,
            "Registrar",
            lambda: CorteControlador.registrar_movimiento_controlador(self),
        ).pack(side="left", padx=8)
        self.crear_boton(botones, "Cancelar", self.ventana_movimiento.destroy).pack(
            side="left", padx=8
        )
        self.concepto_movimiento.focus()
        self.ventana_movimiento.grab_set()
