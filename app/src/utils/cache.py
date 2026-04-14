"""
Módulo de caché para almacenar resultados del clima.

Copyright (c) 2026 Weather App
Licensed under MIT License. See LICENSE file for details.

Este módulo implementa un sistema de caché en memoria que almacena los resultados
de las consultas climáticas durante una hora. Esto reduce las llamadas a las APIs
externas y mejora el rendimiento para consultas repetidas.
"""

import time
import json
from typing import Dict, Any, Optional, Tuple
from threading import Lock

# Duración del caché en segundos (1 hora = 3600 segundos)
CACHE_DURATION = 3600

# Diccionario para almacenar el caché en memoria
_cache: Dict[str, Dict[str, Any]] = {}

# Lock para acceso thread-safe al caché
_cache_lock = Lock()


def _generate_cache_key(city_name: str, temperature_unit: str) -> str:
    """
    Genera una clave única para el caché basada en la ciudad y unidad de temperatura.

    Args:
        city_name (str): Nombre de la ciudad.
        temperature_unit (str): Unidad de temperatura ('celsius' o 'fahrenheit').

    Returns:
        str: Clave única para el caché.
    """
    return f"{city_name.lower().strip()}_{temperature_unit.lower()}"


def _is_cache_valid(cache_entry: Dict[str, Any]) -> bool:
    """
    Verifica si una entrada del caché aún es válida (no ha expirado).

    Args:
        cache_entry (Dict[str, Any]): Entrada del caché con timestamp.

    Returns:
        bool: True si el caché es válido, False si ha expirado.
    """
    current_time = time.time()
    expires_at = cache_entry.get('expires_at', 0)
    return current_time < expires_at


def get_cached_weather(city_name: str, temperature_unit: str) -> Optional[Dict[str, Any]]:
    """
    Obtiene los datos del clima del caché si existen y son válidos.

    Args:
        city_name (str): Nombre de la ciudad.
        temperature_unit (str): Unidad de temperatura.

    Returns:
        Optional[Dict[str, Any]]: Datos del clima si existen en caché válido,
                                  None si no existe o ha expirado.
    """
    #print(_cache)
    cache_key = _generate_cache_key(city_name, temperature_unit)

    with _cache_lock:
        if cache_key in _cache:
            cache_entry = _cache[cache_key]
            if _is_cache_valid(cache_entry):
                print(f"✅ Usando datos del caché para {city_name} ({temperature_unit})")
                return cache_entry['data']
            else:
                # Eliminar entrada expirada
                del _cache[cache_key]
                print(f"⏰ Cachée expirado para {city_name} ({temperature_unit}), eliminando")

    return None


def set_cached_weather(city_name: str, temperature_unit: str, weather_data: Dict[str, Any]) -> None:
    """
    Almacena los datos del clima en el caché con timestamp de expiración.

    Args:
        city_name (str): Nombre de la ciudad.
        temperature_unit (str): Unidad de temperatura.
        weather_data (Dict[str, Any]): Datos del clima a almacenar.
    """
    cache_key = _generate_cache_key(city_name, temperature_unit)
    current_time = time.time()

    cache_entry = {
        'data': weather_data,
        'created_at': current_time,
        'expires_at': current_time + CACHE_DURATION,
        'city': city_name,
        'unit': temperature_unit
    }

    with _cache_lock:
        _cache[cache_key] = cache_entry
        #print(f"💾 Datos almacenados en caché para {city_name} ({temperature_unit})")


def clear_expired_cache() -> int:
    """
    Elimina todas las entradas expiradas del caché.

    Returns:
        int: Número de entradas eliminadas.
    """
    current_time = time.time()
    expired_keys = []

    with _cache_lock:
        for key, entry in _cache.items():
            if not _is_cache_valid(entry):
                expired_keys.append(key)

        for key in expired_keys:
            del _cache[key]

    if expired_keys:
        print(f"🧹 Eliminadas {len(expired_keys)} entradas expiradas del caché")

    return len(expired_keys)


def get_cache_stats() -> Dict[str, Any]:
    """
    Obtiene estadísticas del caché actual.

    Returns:
        Dict[str, Any]: Estadísticas incluyendo total de entradas,
                        entradas válidas y expiradas.
    """
    current_time = time.time()
    total_entries = 0
    valid_entries = 0
    expired_entries = 0

    with _cache_lock:
        total_entries = len(_cache)
        for entry in _cache.values():
            if _is_cache_valid(entry):
                valid_entries += 1
            else:
                expired_entries += 1

    return {
        'total_entries': total_entries,
        'valid_entries': valid_entries,
        'expired_entries': expired_entries,
        'cache_duration_seconds': CACHE_DURATION,
        'cache_duration_hours': CACHE_DURATION / 3600
    }


def clear_all_cache() -> int:
    """
    Elimina todas las entradas del caché (útil para testing o reinicio).

    Returns:
        int: Número de entradas eliminadas.
    """
    with _cache_lock:
        total = len(_cache)
        _cache.clear()

    if total > 0:
        print(f"🗑️  Eliminadas todas las {total} entradas del caché")

    return total