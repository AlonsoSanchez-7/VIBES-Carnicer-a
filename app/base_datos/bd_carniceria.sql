-- ============================================================
-- Carniceria S.G. - Sistema de ventas e inventario (VIBES)
-- Archivo 01: estructura de la base de datos (DDL)
-- Requiere MySQL 8.0.16 o superior (o MariaDB 10.2 o superior)
--
-- NORMALIZACION (tercera forma normal)
--   1FN: todos los campos guardan un solo dato.
--   2FN: cada tabla tiene una llave de un solo campo (id_...), asi ningun
--        dato depende de solo una parte de la llave.
--   3FN: ningun dato depende de otro dato que no sea la llave. Por eso:
--        * Rol, forma de pago y tipo de movimiento son tablas catalogo.
--        * No se guardan datos que se pueden calcular: el stock sale de
--          sumar los lotes (vista existencia), el importe es kilogramos
--          por precio y el total de la venta es la suma de sus importes
--          (vista venta_total), y los totales del corte salen de las
--          ventas y los movimientos de ese dia.
--        * El ticket es la venta misma (su numero es el id_venta).
--        * El precio por kilogramo SI se guarda en detalle_venta porque es
--          el precio de ese momento: el precio del producto puede cambiar.
--
-- TIPOS DE DATOS
--   * VARCHAR solo en textos que cambian de largo (nombres, descripcion,
--     concepto y motivo). Lo demas usa CHAR, DECIMAL, fechas o enteros.
--   * Cada entero tiene un limite acorde a cuantos registros puede tener:
--       TINYINT UNSIGNED   hasta 255            (catalogos)
--       SMALLINT UNSIGNED  hasta 65,535         (usuarios, productos, cortes)
--       INT UNSIGNED       hasta 4,294,967,295  (ventas, lotes, movimientos)
-- ============================================================

CREATE DATABASE IF NOT EXISTS bd_carniceria
    CHARACTER SET utf8mb4
    COLLATE utf8mb4_general_ci;

USE bd_carniceria;

-- ---------- Catalogos ----------

CREATE TABLE rol (
    id_rol  TINYINT UNSIGNED AUTO_INCREMENT PRIMARY KEY,
    nombre  VARCHAR(20) NOT NULL UNIQUE
);

CREATE TABLE forma_pago (
    id_forma_pago  TINYINT UNSIGNED AUTO_INCREMENT PRIMARY KEY,
    nombre         VARCHAR(20) NOT NULL UNIQUE
);

CREATE TABLE tipo_movimiento (
    id_tipo_movimiento  TINYINT UNSIGNED AUTO_INCREMENT PRIMARY KEY,
    nombre              VARCHAR(20) NOT NULL UNIQUE
);

-- ---------- Tablas principales ----------

-- Usuarios que entran al sistema
CREATE TABLE usuario (
    id_usuario       SMALLINT UNSIGNED AUTO_INCREMENT PRIMARY KEY,
    nombre_usuario   VARCHAR(40)       NOT NULL UNIQUE,
    contrasena_hash  CHAR(64)          NOT NULL,      -- SHA2 de 256 bits en texto
    id_rol           TINYINT UNSIGNED  NOT NULL,
    FOREIGN KEY (id_rol) REFERENCES rol (id_rol)
        ON DELETE RESTRICT ON UPDATE CASCADE
);

-- Productos que vende la carniceria (el stock NO se guarda: ver vista existencia)
CREATE TABLE producto (
    id_producto   SMALLINT UNSIGNED AUTO_INCREMENT PRIMARY KEY,
    codigo        CHAR(6)       NOT NULL UNIQUE,      -- P0001, P0002, ...
    nombre        VARCHAR(100)  NOT NULL UNIQUE,
    descripcion   VARCHAR(150)  NULL,
    precio_kg     DECIMAL(8,2)  NOT NULL CHECK (precio_kg > 0),
    stock_minimo  DECIMAL(9,3)  NOT NULL DEFAULT 0 CHECK (stock_minimo >= 0),
    activo        TINYINT UNSIGNED NOT NULL DEFAULT 1 CHECK (activo IN (0, 1))
);   -- activo = 0: producto eliminado de las listas (sus ventas se conservan)

-- Cada entrada de mercancia es un lote con su fecha de caducidad
CREATE TABLE lote (
    id_lote              INT UNSIGNED AUTO_INCREMENT PRIMARY KEY,
    id_producto          SMALLINT UNSIGNED NOT NULL,
    cantidad_recibida    DECIMAL(9,3) NOT NULL CHECK (cantidad_recibida > 0),
    cantidad_disponible  DECIMAL(9,3) NOT NULL CHECK (cantidad_disponible >= 0),
    fecha_entrada        DATE         NOT NULL,
    fecha_caducidad      DATE         NOT NULL,
    FOREIGN KEY (id_producto) REFERENCES producto (id_producto)
        ON DELETE RESTRICT ON UPDATE CASCADE
);

-- Venta (su id_venta es tambien el numero de ticket). El total NO se guarda.
CREATE TABLE venta (
    id_venta       INT UNSIGNED AUTO_INCREMENT PRIMARY KEY,
    id_usuario     SMALLINT UNSIGNED NOT NULL,
    fecha          DATETIME          NOT NULL,
    id_forma_pago  TINYINT UNSIGNED  NOT NULL,
    FOREIGN KEY (id_usuario) REFERENCES usuario (id_usuario)
        ON DELETE RESTRICT ON UPDATE CASCADE,
    FOREIGN KEY (id_forma_pago) REFERENCES forma_pago (id_forma_pago)
        ON DELETE RESTRICT ON UPDATE CASCADE
);

-- Renglones de la venta. El importe NO se guarda (kilogramos x precio_kg).
CREATE TABLE detalle_venta (
    id_detalle   INT UNSIGNED AUTO_INCREMENT PRIMARY KEY,
    id_venta     INT UNSIGNED      NOT NULL,
    id_producto  SMALLINT UNSIGNED NOT NULL,
    kilogramos   DECIMAL(9,3) NOT NULL CHECK (kilogramos > 0),
    precio_kg    DECIMAL(8,2) NOT NULL CHECK (precio_kg > 0),  -- precio de ese momento
    FOREIGN KEY (id_venta) REFERENCES venta (id_venta)
        ON DELETE RESTRICT ON UPDATE CASCADE,
    FOREIGN KEY (id_producto) REFERENCES producto (id_producto)
        ON DELETE RESTRICT ON UPDATE CASCADE
);

-- Dinero que entra o sale de la caja sin ser una venta (fondo, gastos, retiros)
CREATE TABLE movimiento_caja (
    id_movimiento       INT UNSIGNED AUTO_INCREMENT PRIMARY KEY,
    id_usuario          SMALLINT UNSIGNED NOT NULL,
    id_tipo_movimiento  TINYINT UNSIGNED  NOT NULL,
    concepto            VARCHAR(150)  NOT NULL,
    monto               DECIMAL(10,2) NOT NULL CHECK (monto > 0),
    fecha               DATETIME      NOT NULL,
    FOREIGN KEY (id_usuario) REFERENCES usuario (id_usuario)
        ON DELETE RESTRICT ON UPDATE CASCADE,
    FOREIGN KEY (id_tipo_movimiento) REFERENCES tipo_movimiento (id_tipo_movimiento)
        ON DELETE RESTRICT ON UPDATE CASCADE
);

-- Un corte por jornada. Solo se guarda lo que no se puede calcular: el efectivo
-- contado. Los totales salen de las ventas y movimientos de la fecha_jornada.
-- (65,535 cortes alcanzan para mas de 170 anios)
CREATE TABLE corte_caja (
    id_corte         SMALLINT UNSIGNED AUTO_INCREMENT PRIMARY KEY,
    id_usuario       SMALLINT UNSIGNED NOT NULL,
    fecha_jornada    DATE          NOT NULL UNIQUE,
    fecha_hora       DATETIME      NOT NULL,
    efectivo_contado DECIMAL(10,2) NOT NULL CHECK (efectivo_contado >= 0),
    FOREIGN KEY (id_usuario) REFERENCES usuario (id_usuario)
        ON DELETE RESTRICT ON UPDATE CASCADE
);

CREATE TABLE baja_producto (
    id_baja      INT UNSIGNED AUTO_INCREMENT PRIMARY KEY,
    id_producto  SMALLINT UNSIGNED NOT NULL,
    id_usuario   SMALLINT UNSIGNED NOT NULL,
    kilogramos   DECIMAL(9,3) NOT NULL CHECK (kilogramos > 0),
    motivo       VARCHAR(200) NOT NULL,
    fecha        DATETIME     NOT NULL,
    FOREIGN KEY (id_producto) REFERENCES producto (id_producto)
        ON DELETE RESTRICT ON UPDATE CASCADE,
    FOREIGN KEY (id_usuario) REFERENCES usuario (id_usuario)
        ON DELETE RESTRICT ON UPDATE CASCADE
);

-- ---------- Vistas (datos calculados, no guardados) ----------

-- Stock de cada producto = suma de los kilogramos disponibles de sus lotes
CREATE VIEW existencia AS
SELECT p.id_producto, COALESCE(SUM(l.cantidad_disponible), 0) AS stock
FROM producto p
LEFT JOIN lote l ON l.id_producto = p.id_producto
GROUP BY p.id_producto;

-- Total de cada venta = suma de los importes (kilogramos x precio) de sus renglones
CREATE VIEW venta_total AS
SELECT id_venta, SUM(ROUND(kilogramos * precio_kg, 2)) AS total
FROM detalle_venta
GROUP BY id_venta;


-- ============================================================
-- Carniceria S.G. - Archivo 02: datos de prueba (DML)
-- Ejecutar una sola vez, despues del archivo 01_ddl.sql.
-- Las fechas de caducidad se calculan a partir de la fecha de hoy,
-- asi siempre hay productos caducados y por caducar para probar los avisos.
-- ============================================================

USE bd_carniceria;

-- Catalogos (el sistema los necesita para funcionar)
INSERT INTO rol (nombre) VALUES ('administrador'), ('cajero');
INSERT INTO forma_pago (nombre) VALUES ('Efectivo'), ('Tarjeta'), ('Transferencia');
INSERT INTO tipo_movimiento (nombre) VALUES ('Entrada'), ('Salida');

-- Usuarios de prueba (las contrasenas tienen entre 10 y 20 caracteres y se
-- guardan con SHA2, nunca en texto claro).
-- Solo el rol "administrador" puede entrar a Administracion, Corte y Usuarios.
-- administrador / Administrador2026
-- trabajador1   / Trabajador12026
-- trabajador2   / Trabajador22026
INSERT INTO usuario (nombre_usuario, contrasena_hash, id_rol) VALUES
('administrador', SHA2('Administrador2026', 256), 1),
('trabajador1',   SHA2('Trabajador12026', 256),   2),
('trabajador2',   SHA2('Trabajador22026', 256),   2);

-- Productos (el stock sale de sus lotes, no se guarda aqui)
INSERT INTO producto (codigo, nombre, descripcion, precio_kg, stock_minimo) VALUES
('P0001', 'Carne molida 80/20',  'Carne molida de res',        145.00, 10.000),
('P0002', 'Bistec de res',       'Corte fresco pulpa negra',   180.00, 10.000),
('P0003', 'Filete de res',       'Corte fino de res',          260.00,  5.000),
('P0004', 'Filete de cerdo',     'Corte de cerdo',             150.00,  8.000),
('P0005', 'Menudo',              'Menudo de res limpio',        70.00,  5.000),
('P0006', 'Chicharrón',          'Chicharrón de cerdo',        210.00,  3.000),
('P0007', 'Pechuga de pollo',    'Pollo fresco',                98.00, 10.000),
('P0008', 'Pollo entero',        'Pollo fresco',                65.00, 10.000),
('P0009', 'Chuleta de cerdo',    'Chuleta con hueso',          130.00,  6.000);

-- Lotes: id_producto, cantidad recibida, cantidad disponible, entrada y caducidad
INSERT INTO lote (id_producto, cantidad_recibida, cantidad_disponible,
                  fecha_entrada, fecha_caducidad) VALUES
(1, 20.000, 20.000, CURDATE(), DATE_ADD(CURDATE(), INTERVAL 10 DAY)),
(2, 35.000, 35.000, CURDATE(), DATE_ADD(CURDATE(), INTERVAL 2 DAY)),
(3, 12.000, 12.000, CURDATE(), DATE_ADD(CURDATE(), INTERVAL 7 DAY)),
(4,  6.000,  6.000, DATE_SUB(CURDATE(), INTERVAL 5 DAY),
                    DATE_SUB(CURDATE(), INTERVAL 1 DAY)),
(4, 14.000, 14.000, CURDATE(), DATE_ADD(CURDATE(), INTERVAL 5 DAY)),
(5,  4.000,  4.000, CURDATE(), DATE_ADD(CURDATE(), INTERVAL 1 DAY)),
(6,  8.000,  8.000, CURDATE(), DATE_ADD(CURDATE(), INTERVAL 15 DAY)),
(7, 25.000, 25.000, CURDATE(), DATE_ADD(CURDATE(), INTERVAL 3 DAY)),
(8,  3.000,  3.000, DATE_SUB(CURDATE(), INTERVAL 6 DAY),
                    DATE_SUB(CURDATE(), INTERVAL 2 DAY)),
(8, 18.000, 18.000, CURDATE(), DATE_ADD(CURDATE(), INTERVAL 4 DAY)),
(9, 10.000, 10.000, CURDATE(), DATE_ADD(CURDATE(), INTERVAL 6 DAY));
