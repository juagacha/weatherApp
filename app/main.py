"""
Weather App - Función principal para obtener clima de ciudades.

Copyright (c) 2026 Weather App
Licensed under MIT License. See LICENSE file for details.
"""

import requests
import json

from src.utils.validators import validate_temperature_unit
from src.services.geocoding_service import get_city_coordinates
from src.services.weather_service import get_current_weather
from src.utils.formatters import (format_weather_report, format_weather_json)
from src.utils.cache import get_cached_weather, set_cached_weather

def get_weather_for_city(city_name, temperature_unit='celsius'):
    """
    Función principal para obtener el clima de una ciudad con caché inteligente.

    Esta función es el punto de entrada para desarrolladores principiantes. Integra
    geocoding y weather APIs para proporcionar información del clima. Utiliza un
    sistema de caché que almacena los resultados durante 1 hora para mejorar el
    rendimiento en consultas repetidas.

    Args:
        city_name (str): Nombre de la ciudad.
        temperature_unit (str): 'celsius' o 'fahrenheit'. Default: 'celsius'.

    Returns:
        str: JSON con la información del clima.

    Raises:
        ValueError: Si inputs son inválidos o ciudad no encontrada.
        requests.RequestException: Si hay problemas de red.
    """
    try:
        # Paso 1: Validar la entrada del usuario
        temperature_validated = validate_temperature_unit(temperature_unit)

        # Paso 2: Verificar caché
        cached_data = get_cached_weather(city_name, temperature_validated)
        
        if cached_data is not None:
            # Mostrar salida amigable desde caché
            friendly_output = format_weather_report(cached_data)
            print(friendly_output)
            return json.dumps(cached_data, ensure_ascii=False, indent=2)

        # Paso 3: Si no hay caché válido, obtener coordenadas
        coordinates = get_city_coordinates(city_name)
        if coordinates is None:
            raise ValueError(f"No se encontraron coordenadas para la ciudad '{city_name}'.")

        lat, lon, *info_city = coordinates  # Extraer latitud y longitud

        # Paso 4: Obtener datos del clima
        weather_data = get_current_weather(lat, lon, temperature_validated)

        # Paso 5: Crear JSON
        json_output = format_weather_json(weather_data, info_city[1] if info_city else None)

        # Paso 6: Almacenar en caché
        set_cached_weather(city_name, temperature_validated, json_output)

        # Paso 7: Mostrar salida amigable
        friendly_output = format_weather_report(json_output)
        print(friendly_output)

        return json.dumps(json_output, ensure_ascii=False, indent=2)

    except ValueError as e:
        print(f"Error de validación: {e}")
        raise
    except requests.RequestException as e:
        print(f"Error de red o API: {e}")
        raise
    except Exception as e:
        print(f"Error inesperado: {e}")
        raise

if __name__ == "__main__":
    # Ejemplo de uso
    city = input("Ingresa el nombre de la ciudad: ")
    unit = input("Elige unidad de temperatura (celsius/fahrenheit, default celsius): ").strip().lower()
    if unit not in ['celsius', 'fahrenheit'] or unit == '':
        unit = 'celsius'

    try:
        result = get_weather_for_city(city, unit)
        #print("JSON result:")
        #print(result)
    except Exception as e:
        print(f"No se pudo obtener el clima: {e}")