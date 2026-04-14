"""
Módulo de formateadores de salida.

Contiene funciones para formatear y presentar los datos de manera
amigable al usuario, traduciendo códigos de clima y formateando números.
"""

from typing import Dict, Any


# Diccionario que mapea códigos WMO a descripciones del clima
# WMO (World Meteorological Organization) es el estándar internacional
WEATHER_CODE_DESCRIPTIONS = {
    0: "Cielo despejado",
    1: "Mayormente despejado",
    2: "Parcialmente nublado",
    3: "Completamente nublado",
    45: "Niebla",
    48: "Niebla depositada",
    51: "Llovizna ligera",
    53: "Llovizna moderada",
    55: "Llovizna densa",
    61: "Lluvia ligera",
    63: "Lluvia moderada",
    65: "Lluvia fuerte",
    71: "Nieve ligera",
    73: "Nieve moderada",
    75: "Nieve fuerte",
    80: "Aguaceros ligeros",
    81: "Aguaceros moderados",
    82: "Aguaceros fuertes",
    85: "Aguanieve ligero",
    86: "Aguanieve fuerte",
    95: "Tormenta eléctrica",
    96: "Tormenta eléctrica con granizo ligero",
    99: "Tormenta eléctrica con granizo fuerte",
}


def get_weather_description(weather_code: int) -> str:
    """
    Convierte un código WMO de clima a una descripción legible.
    
    Args:
        weather_code (int): Código WMO del clima.
        
    Returns:
        str: Descripción del clima en español.
    """
    # Retorna la descripción si existe, o un mensaje por defecto
    return WEATHER_CODE_DESCRIPTIONS.get(weather_code, "Condición climática desconocida")


def format_weather_report(weather_data: Dict[str, Any]) -> str:
    """
    Formatea los datos del clima en un reporte amigable para el usuario.
    
    Args:
        weather_data (Dict[str, Any]): Diccionario con datos del clima.
        
    Returns:
        str: Reporte formateado en texto legible.
    """
    city = weather_data.get("city", "")
    temperature = weather_data.get("temperature", 0).get("value", 0)
    unit = weather_data.get("temperature", "C").get("unit", "C")
    description = weather_data.get("description", "")
    humidity = weather_data.get("humidity", 0)
    wind_speed = weather_data.get("wind_speed_kmh", 0)
    
     # Símbolo de grado Unicode
    degree_symbol = "°"
    
    # Construir el reporte con formato amigable
    report = f"""
    {'=' * 50}
    🌍 CLIMA EN {city.upper()}
    {'=' * 50}
    
    🌡️  Temperatura: {temperature}{degree_symbol}{unit}
    ☁️  Condición: {description}
    💧 Humedad: {humidity}%
    💨 Velocidad del viento: {wind_speed} km/h
    
    {'=' * 50}
    """
    
    return report


def format_weather_json(weather_data: Dict[str, Any],name_city: str = None) -> Dict[str, Any]:
    """
    Formatea los datos del clima como JSON estructurado.
    
    Args:
        weather_data (Dict[str, Any]): Diccionario con datos del clima.
        
    Returns:
        Dict[str, Any]: Datos formateados como diccionario JSON-serializable.
    """

   
    short_unit = 'C' if weather_data.get("unit", "celsius") == "celsius" else 'F'
    return {
        "city": name_city,
        "temperature": {
            "value": weather_data.get("temperature", 0),
            "unit": short_unit
        },
        "description": get_weather_description(weather_data.get("weather_code", 0)),
        "humidity": weather_data.get("humidity", 0),
        "wind_speed_kmh": weather_data.get("wind_speed", 0),
        "coordinates": {
            "latitude": weather_data.get("latitude", 0),
            "longitude": weather_data.get("longitude", 0)
        }
    }

