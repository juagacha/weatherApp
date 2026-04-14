"""
Paquete de interfaz de usuario.

Exporta las funciones de CLI para acceso fácil desde otros módulos.
"""

from .cli import (
    get_city_input,
    get_temperature_unit,
    display_error,
    display_success,
    get_weather_for_city,
    display_json_output,
)

__all__ = [
    "get_city_input",
    "get_temperature_unit",
    "display_error",
    "display_success",
    "get_weather_for_city",
    "display_json_output",
]
