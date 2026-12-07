from datetime import date
from tkinter import Entry, Frame, Label, StringVar, Toplevel

from controladores.administracion_controlador import AdministracionControlador
from controladores.validaciones import formatear_dinero
from modelos.lote import DIAS_AVISO_CADUCIDAD
from vistas import estilos
from vistas.vista_base import VistaBase

CAMPOS = [
    ("*Nombre:", "nombre"),
    ("*Cantidad (Stock kg):", "cantidad"),
    ("*Precio ($/kg):", "precio"),
    ("Stock mínimo (kg):", "stock_minimo"),
    ("Proveedor / Descripción:", "descripcion"),
    ("Fecha de caducidad (AAAA-MM-DD):", "fecha_caducidad"),
]


class AdministracionVista(VistaBase):
    """Lista de productos para modificarlos y pantalla de modificar producto."""

    def mostrar(self):
        self.borrar_pantalla()
        self.crear_encabezado()
        self.crear_titulo("ADMINISTRACION")
        barra = Frame(self.ventana, bg=estilos.COLOR_FONDO)
        barra.pack(padx=60, fill="x")
        self.crear_boton(
            barra,
            "Buscar",
            lambda: AdministracionControlador.consultar_productos_controlador(self),
            8,
        ).pack(side="left")
        self.buscador = Entry(barra, font=estilos.FUENTE_TEXTO)
        self.buscador.pack(side="left", fill="x", expand=True, padx=6)
        self.buscador.bind(
            "<KeyRelease>",
            lambda e: AdministracionControlador.consultar_productos_controlador(self),
        )
        leyenda = Frame(self.ventana, bg=estilos.COLOR_FONDO)
        leyenda.pack(pady=4)
        for texto, color in (
            ("Caducado", estilos.COLOR_CADUCADO),
            ("Por caducar", estilos.COLOR_POR_CADUCAR),
        ):
            Label(
                leyenda, text=texto, bg=color, font=estilos.FUENTE_TEXTO, padx=8
            ).pack(side="left", padx=6)
        self.zona_lista = self.crear_zona_desplazable(360)
        botones = Frame(self.ventana, bg=estilos.COLOR_FONDO)
        botones.pack(pady=10)
        self.crear_boton(botones, "Regresar", self.aplicacion.mostrar_menu).pack(
            side="left", padx=14
        )
        self.crear_boton(
            botones, "Usuarios", lambda: self.aplicacion.ir_a("usuarios")
        ).pack(side="left", padx=14)
        AdministracionControlador.consultar_productos_controlador(self)

    def mostrar_lista_productos(self, filas):
        for widget in self.zona_lista.winfo_children():
            widget.destroy()
        for numero, (id_producto, nombre, stock, precio, caducidad) in enumerate(filas):
            fondo = estilos.COLOR_FILA_GRIS if numero % 2 == 0 else estilos.COLOR_FONDO
            if caducidad is not None:
                dias = (caducidad - date.today()).days
                if dias < 0:
                    fondo = estilos.COLOR_CADUCADO
                elif dias <= DIAS_AVISO_CADUCIDAD:
                    fondo = estilos.COLOR_POR_CADUCAR
            texto = (
                f"{nombre}   |   {stock:.3f} kg   |   {formatear_dinero(precio)}/kg"
                f"   |   caduca: {caducidad if caducidad else '--'}"
            )
            renglon = Frame(self.zona_lista, bg=fondo)
            renglon.pack(fill="x")
            Label(
                renglon, text=texto, bg=fondo, fg=estilos.COLOR_TEXTO,
                font=estilos.FUENTE_TEXTO, anchor="w",
            ).pack(side="left", padx=8, pady=5)
            self.crear_boton(
                renglon,
                "Modificar",
                lambda id_producto=id_producto: self.mostrar_modificar(id_producto),
                10,
            ).pack(side="right", padx=6, pady=3)
            self.crear_boton(
                renglon,
                "Eliminar",
                lambda id_producto=id_producto, nombre=nombre: (
                    AdministracionControlador.eliminar_producto_controlador(
                        self, id_producto, nombre
                    )
                ),
                10,
            ).pack(side="right", padx=0, pady=3)

    def mostrar_modificar(self, id_producto):
        self.id_producto = id_producto
        self.borrar_pantalla()
        self.crear_encabezado(comando_menu=self.mostrar)
        self.crear_titulo("MODIFICAR PRODUCTO")
        formulario = Frame(
            self.ventana,
            bg=estilos.COLOR_FONDO,
            highlightbackground="gray",
            highlightthickness=1,
        )
        formulario.pack(padx=60, pady=10, fill="x")
        formulario.columnconfigure(1, weight=1)
        for numero, (texto, nombre) in enumerate(CAMPOS):
            fondo = estilos.COLOR_FILA_GRIS if numero % 2 == 0 else estilos.COLOR_FONDO
            etiqueta = self.crear_etiqueta(formulario, texto)
            etiqueta.config(bg=fondo, anchor="w")
            etiqueta.grid(row=numero, column=0, sticky="nsew", ipady=8, ipadx=8)
            variable = StringVar()
            setattr(self, nombre, variable)
            Entry(formulario, textvariable=variable, font=estilos.FUENTE_TEXTO).grid(
                row=numero, column=1, sticky="ew", padx=10, pady=6
            )
        self.crear_etiqueta(
            self.ventana,
            "Si sube el stock, la fecha es la de caducidad de lo que entra. "
            "Si no cambia el stock, la fecha es la del lote que caduca primero.",
        ).pack(pady=4)
        botones = Frame(self.ventana, bg=estilos.COLOR_FONDO)
        botones.pack(pady=14)
        self.crear_boton(
            botones,
            "Guardar Cambios",
            lambda: AdministracionControlador.modificar_producto_controlador(self),
            18,
        ).pack(side="left", padx=10)
        self.crear_boton(botones, "Registrar merma", self.abrir_merma, 18).pack(
            side="left", padx=10
        )
        self.crear_boton(botones, "Cancelar", self.mostrar, 14).pack(
            side="left", padx=10
        )
        AdministracionControlador.cargar_producto_controlador(self)

    def abrir_merma(self):
        self.ventana_merma = Toplevel(self.ventana)
        self.ventana_merma.title(":: Registrar merma ::")
        self.ventana_merma.configure(bg=estilos.COLOR_FONDO)
        self.ventana_merma.resizable(False, False)
        self.ventana_merma.transient(self.ventana)
        self.crear_etiqueta(self.ventana_merma, "*Kilogramos perdidos:").grid(
            row=0, column=0, padx=10, pady=8, sticky="e"
        )
        self.merma_kilogramos = Entry(self.ventana_merma, font=estilos.FUENTE_TEXTO)
        self.merma_kilogramos.grid(row=0, column=1, padx=10, pady=8)
        self.crear_etiqueta(self.ventana_merma, "*Motivo:").grid(
            row=1, column=0, padx=10, pady=8, sticky="e"
        )
        self.merma_motivo = Entry(
            self.ventana_merma, width=34, font=estilos.FUENTE_TEXTO
        )
        self.merma_motivo.grid(row=1, column=1, padx=10, pady=8)
        botones = Frame(self.ventana_merma, bg=estilos.COLOR_FONDO)
        botones.grid(row=2, column=0, columnspan=2, pady=10)
        self.crear_boton(
            botones,
            "Registrar",
            lambda: AdministracionControlador.registrar_merma_controlador(self),
        ).pack(side="left", padx=8)
        self.crear_boton(botones, "Cancelar", self.ventana_merma.destroy).pack(
            side="left", padx=8
        )
        self.merma_kilogramos.focus()
        self.ventana_merma.grab_set()
