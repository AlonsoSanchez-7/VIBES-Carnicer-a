from datetime import datetime
from decimal import Decimal, InvalidOperation

NUMERO_MAXIMO = Decimal("999999")


def convertir_decimal(texto):
    """Convierte un texto en número decimal. Regresa None si no es un número válido."""
    try:
        numero = Decimal(texto.strip().replace(",", "."))
    except InvalidOperation:
        return None
    if not numero.is_finite() or abs(numero) > NUMERO_MAXIMO:
        return None
    return numero


def convertir_fecha(texto):
    """Convierte un texto AAAA-MM-DD en fecha. Regresa None si no es válida."""
    try:
        return datetime.strptime(texto.strip(), "%Y-%m-%d").date()
    except ValueError:
        return None


def redondear(numero, decimales):
    """Redondea un número decimal a 2 o 3 decimales."""
    return numero.quantize(Decimal("0.01") if decimales == 2 else Decimal("0.001"))


def formatear_dinero(valor):
    return f"${valor:,.2f}"


def formatear_kilogramos(valor):
    return f"{valor:,.3f} kg"
