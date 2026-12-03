from tkinter import Frame, Label, Entry, END, messagebox, ttk

from controllers.errores import ErrorAplicacion
from views import estilos as st
from views.vista_base import Vista


class VentaView(Vista):
    def mostrar(self):
        self.preparar()
        st.barra_superior(self.app, True, self.app.ir_menu)
        st.titulo_seccion(self.ventana, "VENTAS")

        try:
            opciones = self.app.ventas.productos_disponibles()
        except ErrorAplicacion as e:
            messagebox.showerror("Error", str(e))
            opciones = []

        cap = Frame(self.ventana, bg=st.COLOR_CREMA)
        cap.pack(pady=6)
        Label(cap, text="Producto:", bg=st.COLOR_CREMA, font=("Segoe UI", 9, "bold")).grid(row=0, column=0, padx=4)
        self.cb_prod = ttk.Combobox(cap, values=opciones, state="readonly", width=38)
        if opciones:
            self.cb_prod.current(0)
        self.cb_prod.grid(row=0, column=1, padx=4)
        Label(cap, text="Kg:", bg=st.COLOR_CREMA, font=("Segoe UI", 9, "bold")).grid(row=0, column=2, padx=4)
        self.ent_kg = Entry(cap, width=12, relief="solid", bd=1, font=("Segoe UI", 10))
        self.ent_kg.grid(row=0, column=3, padx=4)
        self.ent_kg.bind("<Return>", lambda e: self.agregar())
        st.boton(cap, "+ Agregar", self.agregar, ancho=12, fuente=("Georgia", 9)).grid(row=0, column=4, padx=6)

        cols = ("Clave", "Producto", "Corte", "Cantidad", "Subtotal")
        self.tabla = ttk.Treeview(self.ventana, columns=cols, show="headings", height=10)
        for c, a in zip(cols, [90, 190, 160, 110, 120]):
            self.tabla.heading(c, text=c)
            self.tabla.column(c, width=a, anchor="center")
        self.tabla.pack(pady=8, padx=25)

        st.boton(self.ventana, "Quitar seleccionado", self.quitar, ancho=20,
                 fuente=("Georgia", 9)).pack(anchor="w", padx=30)

        total = Frame(self.ventana, bg=st.COLOR_CREMA)
        total.pack(anchor="e", padx=45, pady=2)
        Label(total, text="TOTAL:", bg=st.COLOR_CREMA, font=("Georgia", 11, "bold")).pack(side="left", padx=5)
        self.lbl_total = Label(total, text="$0.00", bg=st.COLOR_FILA, width=15, relief="solid",
                               bd=1, font=("Georgia", 11, "bold"))
        self.lbl_total.pack(side="left")

        pie = Frame(self.ventana, bg=st.COLOR_CREMA)
        pie.pack(pady=10)
        st.boton(pie, "Registrar Venta", self.cobrar).pack(side="left", padx=10)
        st.boton(pie, "Regresar", self.app.ir_menu).pack(side="left", padx=10)

        self.refrescar()

    def refrescar(self):
        for item in self.tabla.get_children():
            self.tabla.delete(item)
        for fila in self.app.ventas.items():
            self.tabla.insert("", END, values=fila)
        self.lbl_total.config(text=f"${self.app.ventas.total():.2f}")

    def agregar(self):
        try:
            self.app.ventas.agregar_item(self.cb_prod.get(), self.ent_kg.get())
        except ErrorAplicacion as e:
            messagebox.showerror("Validación", str(e))
            return
        self.ent_kg.delete(0, END)
        self.refrescar()

    def quitar(self):
        seleccion = self.tabla.selection()
        if not seleccion:
            messagebox.showwarning("Aviso", "Selecciona una línea de la venta.")
            return
        self.app.ventas.quitar_item(self.tabla.index(seleccion[0]))
        self.refrescar()

    def cobrar(self):
        try:
            ticket = self.app.ventas.cobrar()
        except ErrorAplicacion as e:
            messagebox.showerror("Error", str(e))
            return
        messagebox.showinfo("Venta Registrada - Ticket", ticket)
        self.app.ir_ventas()
