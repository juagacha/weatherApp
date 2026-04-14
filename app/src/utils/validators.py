"""
Módulo de validadores de entrada.

Contiene funciones para validar y limpiar las entradas del usuario,
asegurando que los datos sean seguros y válidos antes de procesarlos.
"""

from .exceptions import InvalidInputError


def validate_city_name(city: str) -> str:
    """
    Valida y limpia el nombre de la ciudad.
    
    Args:
        city (str): Nombre de la ciudad ingresado por el usuario.
        
    Returns:
        str: Nombre de la ciudad limpio y validado.
        
    Raises:
        InvalidInputError: Si el nombre de la ciudad no es válido.
    """
    # Validar que la entrada no sea None
    if city is None:
        raise InvalidInputError("El nombre de la ciudad no puede ser None")
    
    # Convertir a string y quitar espacios en blanco
    city_cleaned = str(city).strip()
    
    # Validar que no esté vacío después de limpiar
    if not city_cleaned:
        raise InvalidInputError("El nombre de la ciudad no puede estar vacío")
    
    # Validar longitud mínima y máxima
    if len(city_cleaned) < 2:
        raise InvalidInputError("El nombre de la ciudad debe tener al menos 2 caracteres")
    
    if len(city_cleaned) > 100:
        raise InvalidInputError("El nombre de la ciudad no puede exceder 100 caracteres")
    
    return city_cleaned


def validate_temperature_unit(unit: str) -> str:
    """
    Valida que la unidad de temperatura sea válida.
    
    Args:
        unit (str): Unidad de temperatura (celsius o fahrenheit).
        
    Returns:
        str: Unidad de temperatura normalizada en minúscula.
        
    Raises:
        InvalidInputError: Si la unidad no es válida.
    """
    # Convertir a minúscula y quitar espacios
    unit_normalized = str(unit).strip().lower()
    
    # Validar que sea celsius o fahrenheit
    if unit_normalized not in ("celsius", "fahrenheit"):
        raise InvalidInputError("La unidad de temperatura debe ser 'celsius' o 'fahrenheit'")
    
    return unit_normalized


def validate_latitude(lat: float) -> float:
    """
    Valida que la latitud sea un valor válido.
    
    Args:
        lat (float): Valor de latitud.
        
    Returns:
        float: Latitud validada.
        
    Raises:
        InvalidInputError: Si la latitud no es válida.
    """
    try:
        lat_float = float(lat)
    except (ValueError, TypeError):
        raise InvalidInputError("La latitud debe ser un número válido")
    
    if lat_float < -90 or lat_float > 90:
        raise InvalidInputError("La latitud debe estar entre -90 y 90")
    
    return lat_float


def validate_longitude(lon: float) -> float:
    """
    Valida que la longitud sea un valor válido.
    
    Args:
        lon (float): Valor de longitud.
        
    Returns:
        float: Longitud validada.
        
    Raises:
        InvalidInputError: Si la longitud no es válida.
    """
    try:
        lon_float = float(lon)
    except (ValueError, TypeError):
        raise InvalidInputError("La longitud debe ser un número válido")
    
    if lon_float < -180 or lon_float > 180:
        raise InvalidInputError("La longitud debe estar entre -180 y 180")
    
    return lon_float
