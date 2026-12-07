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
