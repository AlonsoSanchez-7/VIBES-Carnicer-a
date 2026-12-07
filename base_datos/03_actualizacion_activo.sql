-- ============================================================
-- Carniceria S.G. - Archivo 03: actualizacion para quien YA importo la base
-- Agrega la columna "activo" a producto (1 = visible, 0 = eliminado).
-- Ejecutar una sola vez. No borra ningun dato.
-- ============================================================

USE bd_carniceria;

ALTER TABLE producto
    ADD COLUMN activo TINYINT UNSIGNED NOT NULL DEFAULT 1
    CHECK (activo IN (0, 1));
