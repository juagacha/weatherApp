"""
Módulo de modelos de datos.

Define estructuras de datos (dataclasses) para representar la información
de clima de forma tipada y segura. Esto ayuda a mantener el código organizado
y facilita la validación de tipos.
"""

from dataclasses import dataclass


@dataclass
class Coordinates:
    """
    Representa las coordenadas geográficas de una ubicación.
    
    Attributes:
        latitude (float): Latitud en grados decimales (-90 a 90).
        longitude (float): Longitud en grados decimales (-180 a 180).
    """
    latitude: float
    longitude: float


@dataclass
class CurrentWeather:
    """
    Representa las condiciones climáticas actuales.
    
    Attributes:
        temperature (float): Temperatura en grados Celsius.
        humidity (int): Humedad relativa en porcentaje.
        weather_code (int): Código WMO que describe el tipo de clima.
        wind_speed (float): Velocidad del viento en km/h.
    """
    temperature: float
    humidity: int
    weather_code: int
    wind_speed: float


@dataclass
class WeatherReport:
    """
    Estructura principal que contiene toda la información del clima
    para una ciudad específica.
    
    Attributes:
        city_name (str): Nombre de la ciudad.
        country (str): País de la ciudad.
        coordinates (Coordinates): Coordenadas geográficas.
        weather (CurrentWeather): Condiciones climáticas actuales.
        temperature_unit (str): Unidad de temperatura ('C' o 'F').
    """
    city_name: str
    country: str
    coordinates: Coordinates
    weather: CurrentWeather
    temperature_unit: str = "C"
    
    def to_dict(self) -> dict:
        """
        Convierte el reporte a un diccionario para serialización JSON.
        
        Returns:
            dict: Representación en diccionario del reporte.
        """
        return {
            "city": self.city_name,
            "country": self.country,
            "latitude": self.coordinates.latitude,
            "longitude": self.coordinates.longitude,
            "temperature": self.weather.temperature,
            "humidity": self.weather.humidity,
            "weather_code": self.weather.weather_code,
            "wind_speed": self.weather.wind_speed,
            "unit": self.temperature_unit,
        }
