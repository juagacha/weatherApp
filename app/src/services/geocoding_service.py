"""
Servicio de geocodificación.

Copyright (c) 2026 Weather App
Licensed under MIT License. See LICENSE file for details.

Este módulo se encarga de comunicarse con la API de geocodificación de
Open-Meteo para convertir nombres de ciudades en coordenadas geográficas
(latitud y longitud).
"""

import requests
from typing import Dict, Any, Tuple

from config import (GEOCODING_API_URL, REQUEST_TIMEOUT)
from src.utils import (
    validate_city_name,
    CityNotFoundError,
    NetworkError,
    APIError,
)


def get_city_coordinates(city_name: str) -> Tuple[float, float, str, str]:
    """
    Obtiene las coordenadas geográficas de una ciudad usando la API de geocodificación.
    
    Este es el corazón del servicio: responde a una solicitud HTTP hacia la API
    de Open-Meteo, parsea la respuesta, y extrae la información necesaria.
    
    Args:
        city_name (str): Nombre de la ciudad a geocodificar.
        
    Returns:
        Tuple[float, float, str, str]: Una tupla con (latitud, longitud, país, nombre_oficial).
        
    Raises:
        InvalidInputError: Si el nombre de la ciudad no es válido.
        CityNotFoundError: Si la ciudad no se encuentra en la API.
        NetworkError: Si hay problemas de conectividad.
        APIError: Si la API retorna un error.
    """
    # Validar la entrada del usuario
    city_validated = validate_city_name(city_name)
    
    try:
        # Construir los parámetros de la solicitud
        params = {
            "name": city_validated,
            "count": 1,  # Obtener solo el primer resultado
            "language": "es",  # Resultados en español
            "format": "json"
        }
        
        # Realizar la solicitud HTTP GET a la API
        response = requests.get(
            GEOCODING_API_URL,
            params=params,
            timeout=REQUEST_TIMEOUT
        )
        
        # Validar que la solicitud fue exitosa
        response.raise_for_status()
        
        # Parsear la respuesta JSON
        data = response.json()
        
        # Validar que hay resultados
        if not data.get("results"):
            raise CityNotFoundError(
                f"No se encontró la ciudad '{city_validated}'. "
                "Intenta con un nombre diferente o más específico."
            )
        
        # Extraer el primer resultado
        result = data["results"][0]
        
        # Extraer coordinadas y información adicional
        latitude = result.get("latitude")
        longitude = result.get("longitude")
        country = result.get("country", "Desconocido")
        name = result.get("name", city_validated)
        
        return latitude, longitude, country, name
        
    except requests.exceptions.Timeout:
        # Error de timeout: servidor tardó demasiado
        raise NetworkError(
            "La solicitud a la API de geocodificación tardó demasiado tiempo. "
            "Intenta de nuevo más tarde."
        )
    except requests.exceptions.ConnectionError:
        # Error de conexión: no hay conexión a internet o servidor no disponible
        raise NetworkError(
            "No se pudo conectar con la API de geocodificación. "
            "Verifica tu conexión a internet."
        )
    except requests.exceptions.HTTPError as e:
        # Error HTTP: API retornó un código de error
        raise APIError(
            f"La API de geocodificación retornó un error: {e.response.status_code}. "
            "Intenta de nuevo más tarde."
        )
    except requests.exceptions.RequestException as e:
        # Error general en la solicitud
        raise NetworkError(f"Error en la solicitud: {str(e)}")
    except (KeyError, ValueError) as e:
        # Error al parsear la respuesta
        raise APIError(f"Error al procesar la respuesta de la API: {str(e)}")
