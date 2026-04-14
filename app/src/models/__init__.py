"""
Paquete de modelos de datos.

Exporta las clases de modelos para acceso fácil desde otros módulos.
"""

from .weather import Coordinates, CurrentWeather, WeatherReport

__all__ = ["Coordinates", "CurrentWeather", "WeatherReport"]
