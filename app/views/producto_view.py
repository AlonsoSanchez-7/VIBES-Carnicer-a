from tkinter import Frame, Label, Entry, Button, Canvas, END, messagebox, ttk

from controllers.errores import ErrorAplicacion
from views import estilos as st
from views.vista_base import Vista


class ProductoView(Vista):
    """Formulario de registro de productos."""

    def mostrar(self):
        self.preparar()
        st.barra_superior(self.app, True, self.app.ir_menu)
        st.titulo_seccion(self.ventana, "REGISTRO DE PRODUCTOS")

        ctrl = self.app.productos
        frm = Frame(self.ventana, bg=st.COLOR_CREMA)
        frm.pack(pady=10, padx=40, fill="x")
        self.entradas = {
            "nombre": st.campo_formulario(frm, "*Nombre:", 30, 45),
            "cantidad": st.campo_formulario(frm, "*Cantidad (kg):", 30, 45),
            "precio": st.campo_formulario(frm, "*Precio ($/kg):", 30, 45),
            "stock_minimo": st.campo_formulario(frm, "Stock mínimo (kg):", 30, 45, ctrl.stock_minimo_defecto()),
            "caducidad": st.campo_formulario(frm, "Fecha de caducidad (AAAA-MM-DD):", 30, 45, ctrl.caducidad_defecto()),
            "proveedor": st.campo_formulario(frm, "Proveedor:", 30, 45),
        }
        pie = Frame(self.ventana, bg=st.COLOR_CREMA)
        pie.pack(pady=15)
        st.boton(pie, "Registrar", self.registrar).pack(side="left", padx=10)
        st.boton(pie, "Regresar", self.app.ir_menu).pack(side="left", padx=10)

    def registrar(self):
        datos = {k: e.get() for k, e in self.entradas.items()}
        try:
            self.app.productos.registrar(**datos)
        except ErrorAplicacion as e:
            messagebox.showerror("Error", str(e))
            return
        messagebox.showinfo("Éxito", "Producto registrado correctamente.")
        self.app.ir_productos()


class InventarioView(Vista):
    def mostrar(self):
        self.preparar()
        st.barra_superior(self.app, True, self.app.ir_menu)
        st.titulo_seccion(self.ventana, "INVENTARIO DE PRODUCTOS")

        cols = ("ID", "Nombre", "Proveedor/Corte", "Precio/Kg", "Stock (Kg)", "Caducidad", "Estado")
        tabla = ttk.Treeview(self.ventana, columns=cols, show="headings", height=12)
        for c, a in zip(cols, [45, 160, 150, 90, 90, 100, 175]):
            tabla.heading(c, text=c)
            tabla.column(c, width=a, anchor="center")
        tabla.pack(pady=5, padx=25, fill="both", expand=True)

        try:
            for fila in self.app.productos.inventario():
                tabla.insert("", END, values=fila)
        except ErrorAplicacion as e:
            messagebox.showerror("Error", str(e))

        pie = Frame(self.ventana, bg=st.COLOR_CREMA)
        pie.pack(pady=15)
<<<<<<< HEAD
        st.boton(pie, "Regresar", self.app.ir_productos).pack()
=======
        st.boton(pie, "Regresar", self.app.ir_menu).pack()
>>>>>>> 19b6074b7a051560488b0c8cc06ebbd94e2ed51a


class AdministracionView(Vista):
    def mostrar(self):
        self.preparar()
        st.barra_superior(self.app, True, self.app.ir_menu)
        st.titulo_seccion(self.ventana, "ADMINISTRACIÓN DE PRODUCTOS")

        busq = Frame(self.ventana, bg=st.COLOR_CREMA)
        busq.pack(pady=8, anchor="w", padx=40)
        Label(busq, text="Buscar producto:", bg=st.COLOR_CREMA, fg=st.COLOR_TEXTO,
              font=("Segoe UI", 10, "bold")).pack(side="left", padx=(0, 5))
        self.ent_busqueda = Entry(busq, width=32, relief="solid", bd=1, font=("Segoe UI", 10))
        self.ent_busqueda.pack(side="left", padx=5, ipady=3)
        self.ent_busqueda.bind("<KeyRelease>", lambda e: self.cargar_lista())
        self.ent_busqueda.bind("<Return>", lambda e: self.cargar_lista())
        st.boton(busq, "Buscar", self.cargar_lista, ancho=10, fuente=("Georgia", 9)).pack(side="left", padx=8)

        self.contenedor = Frame(self.ventana, bg=st.COLOR_CREMA)
        self.contenedor.pack(pady=8, padx=30, fill="both", expand=True)
        self.cargar_lista()

        pie = Frame(self.ventana, bg=st.COLOR_CREMA)
        pie.pack(pady=10)
        st.boton(pie, "Regresar al Menú", self.app.ir_menu, ancho=20).pack()

    def cargar_lista(self):
        for w in self.contenedor.winfo_children():
            w.destroy()
        canvas = Canvas(self.contenedor, bg=st.COLOR_CREMA, highlightthickness=0)
        scroll = ttk.Scrollbar(self.contenedor, orient="vertical", command=canvas.yview)
        interior = Frame(canvas, bg=st.COLOR_CREMA)
        interior.bind("<Configure>", lambda e: canvas.configure(scrollregion=canvas.bbox("all")))
        ventana_id = canvas.create_window((0, 0), window=interior, anchor="nw")
        canvas.bind("<Configure>", lambda e: canvas.itemconfig(ventana_id, width=e.width))
        canvas.configure(yscrollcommand=scroll.set)

        try:
            productos = self.app.productos.listar_admin(self.ent_busqueda.get())
        except ErrorAplicacion as e:
            messagebox.showerror("Error", str(e))
            productos = []

        for id_p, texto in productos:
            fila = Frame(interior, bg=st.COLOR_FILA, relief="solid", bd=1, height=48)
            fila.pack(pady=4, fill="x")
            fila.pack_propagate(False)
            Label(fila, text=texto, bg=st.COLOR_FILA, fg=st.COLOR_TEXTO,
                  font=("Segoe UI", 9, "bold")).pack(side="left", padx=12)
            Button(fila, text="Modificar", command=lambda i=id_p: self.app.ir_modificar(i),
                   bg=st.COLOR_BOTON, fg=st.COLOR_BLANCO, activebackground=st.COLOR_BOTON_HOVER,
                   activeforeground=st.COLOR_BLANCO, font=("Georgia", 9, "bold"), width=12,
                   relief="flat", cursor="hand2").pack(side="right", padx=12, pady=8)
        if not productos:
            Label(interior, text="No se encontraron productos coincidentes.", bg=st.COLOR_CREMA,
                  fg=st.COLOR_TEXTO, font=("Segoe UI", 10)).pack(pady=20)

        canvas.pack(side="left", fill="both", expand=True)
        scroll.pack(side="right", fill="y")


class ModificarProductoView(Vista):
    def __init__(self, app, id_producto):
        super().__init__(app)
        self.id_producto = id_producto

    def mostrar(self):
        try:
            datos = self.app.productos.obtener(self.id_producto)
        except ErrorAplicacion as e:
            messagebox.showerror("Error", str(e))
            self.app.ir_administracion()
            return

        self.preparar()
        st.barra_superior(self.app, True, self.app.ir_administracion)
        st.titulo_seccion(self.ventana, f"MODIFICAR PRODUCTO (ID: {self.id_producto})")

        frm = Frame(self.ventana, bg=st.COLOR_CREMA)
        frm.pack(pady=15, padx=40, fill="x")
        self.entradas = {
            "nombre": st.campo_formulario(frm, "*Nombre:", 32, 40, datos["nombre"]),
            "cantidad": st.campo_formulario(frm, "*Cantidad (Stock kg):", 32, 40, datos["cantidad"]),
            "precio": st.campo_formulario(frm, "*Precio ($/kg):", 32, 40, datos["precio"]),
            "stock_minimo": st.campo_formulario(frm, "Stock mínimo (kg):", 32, 40, datos["stock_minimo"]),
            "proveedor": st.campo_formulario(frm, "Proveedor / Descripción:", 32, 40, datos["proveedor"]),
            "caducidad": st.campo_formulario(frm, "Fecha de caducidad (AAAA-MM-DD):", 32, 40, datos["caducidad"]),
        }
        pie = Frame(self.ventana, bg=st.COLOR_CREMA)
        pie.pack(pady=15)
        st.boton(pie, "Guardar Cambios", self.guardar).pack(side="left", padx=10)
        st.boton(pie, "Cancelar", self.app.ir_administracion).pack(side="left", padx=10)

    def guardar(self):
        datos = {k: e.get() for k, e in self.entradas.items()}
        try:
            self.app.productos.modificar(self.id_producto, **datos)
        except ErrorAplicacion as e:
            messagebox.showerror("Error", str(e))
            return
        messagebox.showinfo("Éxito", "Producto modificado correctamente.")
        self.app.ir_administracion()
