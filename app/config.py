"""
Módulo de configuración centralizada de la aplicación.

Copyright (c) 2026 Weather App
Licensed under MIT License. See LICENSE file for details.

Este módulo contiene todas las constantes, URLs de APIs y configuraciones
que necesita la aplicación para funcionar. Aquí se centraliza la configuración
para facilitar cambios futuros y mantener el código limpio.
"""

# URLs base para las APIs de Open-Meteo
GEOCODING_API_URL = "https://geocoding-api.open-meteo.com/v1/search"
WEATHER_API_URL = "https://api.open-meteo.com/v1/forecast"

# Parámetros de la API de clima
WEATHER_VARIABLES = [
    "temperature_2m",
    "relative_humidity_2m",
    "weather_code",
    "wind_speed_10m"
]

# Timeout para las peticiones HTTP (en segundos)
REQUEST_TIMEOUT = 10

# Límite de reintentos para peticiones fallidas
MAX_RETRIES = 3

# Mensaje de error por defecto
DEFAULT_ERROR_MESSAGE = "Ocurrió un error inesperado"
