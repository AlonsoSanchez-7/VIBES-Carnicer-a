"""Configuración central del sistema (única fuente de constantes)."""
import os

BASE_DIR = os.path.dirname(os.path.abspath(__file__))

BD = {
    "host": "127.0.0.1",
    "user": "root",
    "password": "",
    "database": "bd_carniceriasg",
}

# Clave para entrar al Corte (puede sobreescribirse con una variable de entorno)
CLAVE_CORTE = os.environ.get("CARNICERIA_CLAVE_CORTE", "vibes2026")

STOCK_MINIMO_DEFECTO = 5.0
DIAS_CADUCIDAD_DEFECTO = 5
DIAS_ALERTA_CADUCIDAD = 2

RUTA_LOGO = os.path.join(BASE_DIR, "logo_carniceria.png")
