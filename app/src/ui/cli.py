"""
Interfaz de línea de comandos (CLI).

Este módulo implementa la interacción con el usuario a través de la terminal,
presentando un menú intuitivo y recibiendo sus inputs de forma segura.
"""

from typing import Tuple
import json

from src.utils import (
    validate_city_name,
    validate_temperature_unit,
    format_weather_report,
    format_weather_json,
    InvalidInputError,
)
from src.services import get_city_coordinates, get_current_weather


def get_city_input() -> str:
    """
    Solicita al usuario que ingrese un nombre de ciudad.
    
    Returns:
        str: Nombre de la ciudad ingresado y validado.
        
    Raises:
        InvalidInputError: Si la entrada no es válida.
    """
    print("\n" + "=" * 50)
    print("🌍 CONSULTA DE CLIMA")
    print("=" * 50 + "\n")
    
    city = input("Ingresa el nombre de la ciudad: ").strip()
    
    # La validación se hará en la función get_weather_for_city
    return city


def get_temperature_unit() -> str:
    """
    Solicita al usuario que elija la unidad de temperatura.
    
    Returns:
        str: Unidad de temperatura elegida ('C' o 'F').
        
    Raises:
        InvalidInputError: Si la opción no es válida.
    """
    print("\n¿En qué unidad deseas ver la temperatura?")
    print("  [C] Celsius (°C)")
    print("  [F] Fahrenheit (°F)")
    
    unit = input("\nElige una opción (C/F): ").strip().upper()
    
    # Validar la opción ingresada
    if unit not in ("C", "F"):
        raise InvalidInputError("Por favor, elige 'celsius' o 'fahrenheit'")
    
    return unit


def display_error(error_message: str) -> None:
    """
    Muestra un mensaje de error de forma amigable al usuario.
    
    Args:
        error_message (str): Mensaje de error a mostrar.
    """
    print("\n" + "❌ " + "=" * 47)
    print(f"ERROR: {error_message}")
    print("=" * 50)


def display_success(weather_data: dict) -> None:
    """
    Muestra el reporte del clima de forma formateada.
    
    Args:
        weather_data (dict): Diccionario con los datos del clima.
    """
    report = format_weather_report(weather_data)
    print(report)


def get_weather_for_city() -> dict:
    """
    Función principal que coordina toda la interacción con el usuario
    para obtener y mostrar el clima de una ciudad.
    
    Este es el orquestador que:
    1. Solicita el nombre de la ciudad
    2. Solicita la unidad de temperatura
    3. Obtiene las coordenadas de la API de geocodificación
    4. Obtiene el clima de la API de clima
    5. Formatea y muestra los resultados
    
    Returns:
        dict: Datos del clima obtenidos, o None si hay error.
    """
    try:
        # Paso 1: Obtener entrada del usuario
        city_name = get_city_input()
        temperature_unit = get_temperature_unit()
        
        print("\n⏳ Buscando información del clima...")
        
        # Paso 2: Obtener coordenadas de la ciudad
        latitude, longitude, country, city_official = get_city_coordinates(city_name)
        
        # Paso 3: Obtener datos del clima con las coordenadas
        weather_info = get_current_weather(latitude, longitude, temperature_unit)
        
        # Paso 4: Construir el reporte completo
        weather_data = {
            "city": city_official,
            "country": country,
            "latitude": latitude,
            "longitude": longitude,
            "temperature": weather_info["temperature"],
            "humidity": weather_info["humidity"],
            "weather_code": weather_info["weather_code"],
            "wind_speed": weather_info["wind_speed"],
            "unit": temperature_unit,
            "description": "Clima obtenido exitosamente"  # Se actualiza en main.py
        }
        
        return weather_data
        
    except (InvalidInputError, CityNotFoundError) as e:
        display_error(f"Dato inválido: {e}")
    except (NetworkError, APIError) as e:
        display_error(f"Error de comunicación: {e}")
    except Exception as e:
        # Mostrar error al usuario y retornar None
        display_error(str(e))
        return None
        display_error(f"Error no controlado: {e}")
    return None


def display_json_output(weather_data: dict) -> None:
    """
    Muestra los datos del clima en formato JSON.
    
    Args:
        weather_data (dict): Diccionario con los datos del clima.
    """
    json_data = format_weather_json(weather_data)
    print("\n📋 DATOS EN FORMATO JSON:")
    print("=" * 50)
    print(json.dumps(json_data, ensure_ascii=False, indent=2))
    print("=" * 50)
