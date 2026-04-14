"""
Configuración global para los tests con pytest.

Este archivo contiene fixtures, configuraciones y hooks que se aplican
a todos los tests de la suite. Se ejecuta automáticamente cuando pytest
inicia.
"""

import pytest
import sys
import os

# Agregar el directorio padre al path para importar módulos de la app
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))


@pytest.fixture(scope="session")
def app_config():
    """
    Fixture de sesión que proporciona configuración global de la app.
    
    Se ejecuta una sola vez por sesión de tests.
    """
    return {
        "API_TIMEOUT": 5,
        "MAX_RETRIES": 3,
        "UNICODE_SUPPORT": True
    }


@pytest.fixture(autouse=True)
def reset_mocks():
    """
    Fixture que se ejecuta automáticamente antes de cada test
    para limpiar mocks y estado.
    """
    from unittest.mock import patch
    yield
    # Cleanup después de cada test
    patch.stopall()


@pytest.fixture
def mock_requests():
    """Fixture que proporciona un mock de requests configurado."""
    from unittest.mock import Mock
    mock = Mock()
    mock.get = Mock()
    mock.post = Mock()
    return mock


@pytest.fixture
def valid_city_names():
    """Fixture que proporciona nombres de ciudades válidas para tests."""
    return [
        "Madrid",
        "Barcelona",
        "Nueva York",
        "Tokyo",
        "París",
        "São Paulo",
        "Hong Kong",
        "Estambul"
    ]


@pytest.fixture
def invalid_city_names():
    """Fixture que proporciona nombres de ciudades inválidas para tests."""
    return [
        "",
        "   ",
        "A",
        "X" * 101,
        None
    ]


@pytest.fixture
def valid_coordinates():
    """Fixture que proporciona coordenadas válidas para tests."""
    return [
        (40.4168, -3.7038),      # Madrid
        (51.5074, -0.1278),      # Londres
        (-33.8688, 151.2093),    # Sídney
        (0, 0),                  # Punto en el Ecuador
        (90, 0),                 # Polo Norte
        (-90, 0)                 # Polo Sur
    ]


@pytest.fixture
def invalid_coordinates():
    """Fixture que proporciona coordenadas inválidas para tests."""
    return [
        (91, 0),                 # Latitud > 90
        (-91, 0),                # Latitud < -90
        (0, 181),                # Longitud > 180
        (0, -181),               # Longitud < -180
        ("abc", 0),              # Latitud no numérica
        (0, "xyz")               # Longitud no numérica
    ]


@pytest.fixture
def weather_descriptions_test_cases():
    """Fixture que proporciona casos de prueba para descripciones de clima."""
    return [
        (0, "Cielo despejado"),
        (1, "Mayormente despejado"),
        (2, "Parcialmente nublado"),
        (3, "Completamente nublado"),
        (45, "Niebla"),
        (61, "Lluvia ligera"),
        (63, "Lluvia moderada"),
        (65, "Lluvia fuerte"),
        (71, "Nieve ligera"),
        (95, "Tormenta eléctrica")
    ]


@pytest.fixture
def temperature_conversion_test_cases():
    """Fixture que proporciona casos de prueba para conversión de temperatura."""
    return [
        # (celsius, target_unit, expected_fahrenheit)
        (0, "F", 32.0),
        (100, "F", 212.0),
        (-40, "F", -40.0),
        (22, "F", 71.6),
        (-10, "F", 14.0),
        (37, "C", 37),      # Mantener Celsius
        (0, "C", 0)
    ]


# ==================== CONFIGURACIÓN DE LOGGING ====================

import logging

# Crear logger para tests
logger = logging.getLogger("test_weather_app")
logger.setLevel(logging.DEBUG)

# Handler para capturar logs durante tests
handler = logging.StreamHandler()
formatter = logging.Formatter(
    '%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
handler.setFormatter(formatter)
logger.addHandler(handler)


@pytest.fixture
def caplog_test():
    """Fixture que permite capturar logs durante tests."""
    return logger


# ==================== MARKERS ====================

def pytest_configure(config):
    """Registra markers personalizados."""
    config.addinivalue_line(
        "markers",
        "unit: marca tests unitarios de módulos individuales"
    )
    config.addinivalue_line(
        "markers",
        "integration: marca tests que requieren integración entre módulos"
    )
    config.addinivalue_line(
        "markers",
        "slow: marca tests que son lentos (no ejecutar siempre)"
    )
    config.addinivalue_line(
        "markers",
        "requires_network: marca tests que requieren conexión de red real"
    )


# ==================== HOOKS ====================

def pytest_collection_modifyitems(config, items):
    """Modifica items de tests para agregar markers automáticamente."""
    for item in items:
        # Agregar marker 'unit' a todos los tests por defecto
        if "test_" in item.nodeid:
            item.add_marker(pytest.mark.unit)
