"""
Módulo de excepciones personalizadas.

Define excepciones personalizadas para manejar errores específicos de la
aplicación de forma más clara y controlada. Cada excepción hereda de
Exception para mantener compatibilidad con Python estándar.
"""


class WeatherAppException(Exception):
    """Excepción base para toda la aplicación de clima."""
    pass


class CityNotFoundError(WeatherAppException):
    """Se lanza cuando la ciudad ingresada no se encuentra en la API de geocodificación."""
    pass


class APIError(WeatherAppException):
    """Se lanza cuando hay un error en la comunicación con las APIs externas."""
    pass


class NetworkError(WeatherAppException):
    """Se lanza cuando hay problemas de conectividad o timeout en la red."""
    pass


class InvalidInputError(WeatherAppException):
    """Se lanza cuando la entrada del usuario no es válida."""
    pass


class WeatherDataError(WeatherAppException):
    """Se lanza cuando hay un problema al procesar los datos del clima."""
    pass
