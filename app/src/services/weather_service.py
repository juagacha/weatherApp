"""
Servicio de clima.

Copyright (c) 2026 Weather App
Licensed under MIT License. See LICENSE file for details.

Este módulo se encarga de comunicarse con la API de pronóstico del clima
de Open-Meteo para obtener las condiciones climáticas actuales basadas
en coordenadas geográficas.
"""

import requests
from typing import Dict, Any

from config import WEATHER_API_URL, REQUEST_TIMEOUT, WEATHER_VARIABLES
from src.utils import (
    validate_latitude,
    validate_longitude,
    NetworkError,
    APIError,
    WeatherDataError,
)
from src.models import CurrentWeather, Coordinates


def get_current_weather(
    latitude: float,
    longitude: float,
    temperature_unit: str = "C"
) -> Dict[str, Any]:
    """
    Obtiene las condiciones climáticas actuales para unas coordenadas específicas.
    
    Esta función realiza una solicitud HTTP a la API de clima de Open-Meteo
    y parsea los datos del pronóstico actual.
    
    Args:
        latitude (float): Latitud en grados decimales.
        longitude (float): Longitud en grados decimales.
        temperature_unit (str): Unidad de temperatura ('C' o 'F'). Por defecto 'C'.
        
    Returns:
        Dict[str, Any]: Diccionario con los datos del clima incluyendo temperatura,
                        humedad, descripción, velocidad del viento.
        
    Raises:
        InvalidInputError: Si las coordenadas son inválidas.
        NetworkError: Si hay problemas de conectividad.
        APIError: Si la API retorna un error.
        WeatherDataError: Si hay un problema al procesar los datos.
    """
    # Validar que las coordenadas sean válidas
    lat_validated = validate_latitude(latitude)
    
    lon_validated = validate_longitude(longitude)
    
    
    try:
        # Construir los parámetros de la solicitud
        params = {
            "latitude": lat_validated,
            "longitude": lon_validated,
            "current": ",".join(WEATHER_VARIABLES),  # Solicitar variables específicas
            "temperature_unit": temperature_unit,  # Unidad deseada
            "wind_speed_unit": "kmh",  # Velocidad del viento en km/h
            "timezone": "auto"  # Zona horaria automática según ubicación
        }
        
        # Realizar la solicitud HTTP GET a la API
        response = requests.get(
            WEATHER_API_URL,
            params=params,
            timeout=REQUEST_TIMEOUT
        )
        if response.status_code == 400:
            print(response.json())
        
        # Validar que la solicitud fue exitosa
        response.raise_for_status()
        
        # Parsear la respuesta JSON
        data = response.json()
        #print(data)
        # Validar que hay datos actuales
        if "current" not in data:
            raise WeatherDataError("La respuesta de la API no contiene datos actuales")
        
        # Extraer datos del clima actual
        current_data = data["current"]
        
        weather_info = {
            "latitude": lat_validated,
            "longitude": lon_validated,
            "temperature": current_data.get("temperature_2m", 0),
            "humidity": current_data.get("relative_humidity_2m", 0),
            "weather_code": current_data.get("weather_code", 0),
            "wind_speed": current_data.get("wind_speed_10m", 0),
            "unit": temperature_unit
        }
        
        return weather_info
        
    except requests.exceptions.Timeout:
        # Error de timeout: servidor tardó demasiado
        raise NetworkError(
            "La solicitud a la API de clima tardó demasiado tiempo. "
            "Intenta de nuevo más tarde."
        )
    except requests.exceptions.ConnectionError:
        # Error de conexión: no hay conexión a internet o servidor no disponible
        raise NetworkError(
            "No se pudo conectar con la API de clima. "
            "Verifica tu conexión a internet."
        )
    except requests.exceptions.HTTPError as e:
        # Error HTTP: API retornó un código de error
        raise APIError(
            f"La API de clima retornó un error: {e.response.status_code}. "
            "Intenta de nuevo más tarde."
        )
    except requests.exceptions.RequestException as e:
        # Error general en la solicitud
        raise NetworkError(f"Error en la solicitud: {str(e)}")
    except (KeyError, ValueError) as e:
        # Error al parsear la respuesta
        raise APIError(f"Error al procesar la respuesta de la API: {str(e)}")
