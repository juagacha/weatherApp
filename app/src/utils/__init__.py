"""
Paquete de utilidades.

Exporta las excepciones, validadores y formateadores para acceso fácil.
"""

from .exceptions import (
    WeatherAppException,
    CityNotFoundError,
    APIError,
    NetworkError,
    InvalidInputError,
    WeatherDataError,
)
from .validators import (
    validate_city_name,
    validate_temperature_unit,
    validate_latitude,
    validate_longitude,
)
from .formatters import (
    get_weather_description,
    format_weather_report,
    format_weather_json,
)
from .cache import (
    get_cached_weather,
    set_cached_weather,
    clear_expired_cache,
    get_cache_stats,
    clear_all_cache,
)

__all__ = [
    "WeatherAppException",
    "CityNotFoundError",
    "APIError",
    "NetworkError",
    "InvalidInputError",
    "WeatherDataError",
    "validate_city_name",
    "validate_temperature_unit",
    "validate_latitude",
    "validate_longitude",
    "get_weather_description",
    "format_weather_report",
    "format_weather_json",
    "get_cached_weather",
    "set_cached_weather",
    "clear_expired_cache",
    "get_cache_stats",
    "clear_all_cache",
]
