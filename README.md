# Proyecto VIBES — Sistema de ventas e inventario para carnicería (código)

Prototipo de escritorio desarrollado por el Equipo 2 de la Universidad Tecnológica de Durango (Tecnologías de la Información e Innovación Digital, Proyecto Integrador I, 4°B) para apoyar las ventas y el inventario de Carnicería SG.

Este repositorio contiene el **código fuente** del sistema. La documentación y la evidencia del proyecto (actividades A01 a A18) están en el portafolio del equipo.

## Problema

En la carnicería, el registro de ventas por peso, el control del inventario y el corte de caja se hacían de forma manual. Esto hacía más lento el registro, dificultaba conocer el stock y las fechas de caducidad, y aumentaba el riesgo de errores en los totales y en el corte diario.

## Funciones del sistema

- Iniciar sesión y registrarse (la contraseña lleva de 10 a 20 caracteres y se guarda cifrada).
- **Ventas** por peso (kilogramos): búsqueda de productos por nombre o código, con los **kg disponibles junto al nombre** (se restan al agregar a la venta y se descuentan del inventario al confirmar), subtotales y total al instante, forma de pago y ticket en pantalla.
- **Productos**: registro de producto nuevo o entrada de inventario si el producto ya existe, con su fecha de caducidad.
- **Avisos automáticos al entrar**: el sistema avisa de los productos **por caducar** (2 días o menos) y de los **ya caducados**, cada uno con un color distinto, y de los productos con stock bajo.
- **Administración** (solo administrador): lista de productos con colores de caducidad, modificar productos, eliminar productos (si nunca se vendieron se borran con sus lotes y mermas; si ya tienen ventas se quitan de las listas y su historial se conserva en los cortes) y registrar mermas con su motivo.
- **Usuarios** (solo administrador): consultar y eliminar usuarios.
- **Corte** (solo administrador): botones de **corte diario** y **corte semanal** con las métricas de un corte de caja: número de ventas, kilogramos vendidos, total vendido, ticket promedio, producto más vendido, ventas por forma de pago, entradas y salidas de caja, mermas, efectivo esperado y diferencia contra el efectivo contado.
- **Terminar la jornada**: al pulsar Salir en el menú y elegir terminar la jornada, aparece el corte diario para guardarlo (también lo pueden hacer los cajeros).

## Roles

| Rol | Puede entrar a |
| --- | --- |
| Administrador | Administración, Productos, Corte, Ventas y Usuarios |
| Cajero | Productos y Ventas, y el corte diario al terminar la jornada |

Quien se registra desde la pantalla Registrarse queda como **cajero**. El administrador ya viene creado en los datos de prueba.

## Tecnologías

- Python y Programación Orientada a Objetos.
- Tkinter, para la interfaz gráfica de escritorio.
- MySQL, para guardar productos, ventas e inventario (con `mysql-connector-python`).
- Patrón **Modelo – Vista – Controlador**.

## Estructura de la entrega

```
carniceria_proyecto/
├── codigo/                      # Solo el código (modelo, vista, controlador)
│   ├── main.py                  # Ventana principal y cambio de pantallas
│   ├── conexionBD.py            # Conexión a la base de datos
│   ├── modelos/                 # Modelo: clases que hablan con la base de datos
│   │   ├── usuario.py   producto.py   lote.py   baja_producto.py
│   │   ├── venta.py     detalle_venta.py
│   │   └── movimiento_caja.py   corte_caja.py
│   ├── controladores/           # Controlador: validan y conectan vista y modelo
│   │   ├── acceso_controlador.py   productos_controlador.py
│   │   ├── administracion_controlador.py   usuarios_controlador.py
│   │   ├── ventas_controlador.py   corte_controlador.py
│   │   └── alertas_controlador.py   validaciones.py
│   ├── vistas/                  # Vista: pantallas de Tkinter (según Figma)
│   │   ├── vista_base.py   estilos.py
│   │   ├── acceso_vista.py   menu_vista.py   productos_vista.py
│   │   ├── administracion_vista.py   usuarios_vista.py
│   │   └── ventas_vista.py   corte_vista.py
│   └── imagenes/                # Logo de la carnicería (lo usan las pantallas)
└── documentacion/               # Todo lo demás
    ├── README.md   CREDITOS.md   DECLARACION_USO_IA.md   LICENSE
    ├── requirements.txt   .gitignore
    └── base_datos/
        ├── bd_carniceria.sql    # Estructura y datos de prueba juntos (para importar)
        ├── 01_ddl.sql           # Solo la estructura
        ├── 02_dml.sql           # Solo los datos de prueba
        └── 03_actualizacion_activo.sql  # Solo si ya había importado la base antes
```

Cómo trabajan juntas las tres partes: la **vista** dibuja la pantalla y, cuando se pulsa un botón, llama a un método del **controlador** pasándose a sí misma (`self`). El controlador lee y valida lo que escribió la persona y usa las clases del **modelo** para guardar o consultar en MySQL.

## Instalación y uso

1. Instalar Python 3.10 o superior (con Tkinter) y tener MySQL encendido (por ejemplo con XAMPP).
2. Instalar la librería de conexión:
   ```
   pip install -r documentacion/requirements.txt
   ```
3. Crear la base de datos importando el archivo `documentacion/base_datos/bd_carniceria.sql` (en phpMyAdmin con *Importar*, o por consola):
   ```
   mysql -u root < documentacion/base_datos/bd_carniceria.sql
   ```
   También se puede hacer por partes con `01_ddl.sql` y después `02_dml.sql`.
   Si ya había importado una versión anterior de la base, no hace falta borrarla: basta ejecutar `03_actualizacion_activo.sql`, que solo agrega la columna `activo` a `producto`.
4. Revisar los datos de conexión en `codigo/conexionBD.py` (host, usuario y contraseña de MySQL) y cambiarlos si en su computadora son distintos.
5. Ejecutar el sistema desde la carpeta `codigo`:
   ```
   cd codigo
   python main.py
   ```
   La ventana se puede maximizar y las pantallas se ajustan al nuevo tamaño.

### Usuarios de prueba

| Usuario | Contraseña | Rol |
| --- | --- | --- |
| administrador | Administrador2026 | administrador |
| trabajador1 | Trabajador12026 | cajero |
| trabajador2 | Trabajador22026 | cajero |

Son datos de prueba del equipo: no deben usarse en un negocio real.

Los datos de prueba incluyen productos con lotes ya caducados y por caducar (sus fechas se calculan con la fecha de hoy), para ver los avisos al iniciar sesión.

## Pantallas

Pantalla inicial → Iniciar sesión ⇄ Registrarse → Menú principal → Administración (→ Modificar producto, Usuarios), Productos, Corte y Ventas.

## Base de datos (`bd_carniceria`)

La base está **normalizada hasta la tercera forma normal**:

- **Catálogos:** `rol`, `forma_pago` y `tipo_movimiento` (en lugar de repetir textos en cada registro).
- **Tablas principales:** `usuario`, `producto` (con la columna `activo`: 0 significa eliminado de las listas), `lote`, `venta`, `detalle_venta`, `movimiento_caja`, `corte_caja` y `baja_producto`.
- **Vistas:** `existencia` (stock de cada producto) y `venta_total` (total de cada venta).
- **No se guardan datos que se pueden calcular:** el stock es la suma de los lotes disponibles, el importe de cada renglón es kilogramos por precio, el total de la venta es la suma de sus importes, y los totales del corte salen de las ventas y los movimientos de caja de ese día. Así los datos nunca se contradicen.
- **El ticket es la venta misma:** su número es el `id_venta`.
- **El precio por kilogramo sí se guarda en `detalle_venta`**, porque es el precio de ese momento y el precio del producto puede cambiar después.
- **Cada entrada de mercancía es un lote** con su fecha de caducidad y los kilogramos que quedan disponibles.
- **Tipos de datos:** `VARCHAR` solo en textos que cambian de largo (nombres, descripción, concepto y motivo); el resto usa `CHAR`, `DECIMAL`, fechas y enteros. Cada entero tiene un límite acorde a su uso: `TINYINT UNSIGNED` (hasta 255) para catálogos, `SMALLINT UNSIGNED` (hasta 65,535) para usuarios, productos y cortes, e `INT UNSIGNED` para ventas, lotes y movimientos.
- Al vender, el sistema descuenta primero del lote que caduca antes y **no vende lotes caducados**.
- Una merma descuenta kilogramos del inventario y guarda el motivo en `baja_producto`.

## Reglas de negocio principales

- El importe de cada renglón es el peso por el precio por kilogramo.
- El peso debe ser un número mayor que cero y no puede superar el inventario disponible para vender.
- Se debe elegir un producto de la lista para agregarlo a la venta.
- Un producto se avisa como "por caducar" cuando faltan 2 días o menos para su fecha de caducidad.
- El corte diario solo se guarda con la fecha de hoy y una sola vez por día (se guarda el efectivo contado; lo demás se calcula).
- El efectivo esperado en caja es: ventas en efectivo + entradas de caja − salidas de caja.

## Diferencias con el diseño de Figma

- Ventas: se agregó la columna *Precio por kg* y la lista *Forma de pago* (el corte las necesita).
- Productos y Modificar producto: se agregó el campo *Proveedor / Descripción* en ambas pantallas, y la fecha de caducidad es obligatoria al registrar.
- Modificar producto: se agregó el botón *Registrar merma*.
- Corte: la pantalla muestra métricas, botones de corte diario y semanal, y la sección de caja (efectivo contado y movimientos).
- Administración: se agregó el botón *Usuarios* y la leyenda de colores de caducidad.
- Ya no hay pantalla de contraseña: Administración, Corte y Usuarios solo aparecen para el rol administrador.

## Limitaciones

- Es un prototipo de escritorio para uso local con MySQL local; no es un sistema en línea.
- El ticket se muestra en pantalla; no se usa impresora.
- La base no guarda el costo de los productos, por lo que el corte muestra el total vendido y no la ganancia.

## Equipo

- Gabriel Isaac Arambula Alvarez
- Brandon Israel Carbajal Perez
- Sonia Vanessa Castillo Dominguez
- Edgar Iván Gutierrez Cervantes
- Sergio Alonso Sánchez Ayala

Docente: M.T.I. Raúl Iván Herrera González.

Colaboración: Carnicería SG, representada por Leonel Sifuentes. El detalle está en [CREDITOS.md](CREDITOS.md).

## Más información

- [CREDITOS.md](CREDITOS.md) — integrantes, docente, colaboración y fuentes.
- [DECLARACION_USO_IA.md](DECLARACION_USO_IA.md) — declaración sobre el apoyo de inteligencia artificial.
- [LICENSE](LICENSE) — licencia MIT.
