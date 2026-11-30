from tkinter import Frame, Entry, END, messagebox, ttk

from controllers.errores import ErrorAplicacion
from views import estilos as st
from views.vista_base import Vista


class CorteView(Vista):
    def mostrar(self):
        self.preparar()
        st.barra_superior(self.app, True, self.app.ir_menu)
        st.titulo_seccion(self.ventana, "CORTE")

        sup = Frame(self.ventana, bg=st.COLOR_CREMA)
        sup.pack(pady=4, anchor="w", padx=45)
        st.boton(sup, "Buscar", self.actualizar, ancho=10, fuente=("Georgia", 9)).pack(side="left", padx=5)
        self.ent_fecha = Entry(sup, width=30, relief="solid", bd=1)
        self.ent_fecha.insert(0, self.app.corte.fecha_hoy())
        self.ent_fecha.pack(side="left", padx=5, ipady=2)
        self.ent_fecha.bind("<Return>", lambda e: self.actualizar())

        cols = ("Fecha", "Ventas realizadas", "Kg vendidos", "Ingresos")
        self.tabla = ttk.Treeview(self.ventana, columns=cols, show="headings", height=10)
        for c, a in zip(cols, [140, 180, 180, 150]):
            self.tabla.heading(c, text=c)
            self.tabla.column(c, width=a, anchor="center")
        self.tabla.pack(pady=10, padx=25)

        pie = Frame(self.ventana, bg=st.COLOR_CREMA)
        pie.pack(pady=15)
        st.boton(pie, "Regresar", self.app.ir_menu, ancho=20).pack()
        self.actualizar()

    def actualizar(self):
        try:
            fila = self.app.corte.obtener_corte(self.ent_fecha.get())
        except ErrorAplicacion as e:
            messagebox.showerror("Error", str(e))
            return
        for item in self.tabla.get_children():
            self.tabla.delete(item)
        self.tabla.insert("", END, values=fila)
