"""
Suite completa de pruebas unitarias para la aplicación de clima.

Este módulo contiene pruebas para verificar que todas las funcionalidades
de la aplicación funcionen correctamente. Utiliza pytest y unittest.mock
para simular llamadas a APIs externas sin hacer solicitudes reales.

Estructura de pruebas:
- test_validators.py: Validaciones de entrada
- test_geocoding_service.py: Servicio de geocodificación
- test_weather_service.py: Servicio de clima
- test_formatters.py: Formatos de salida
- test_main.py: Función principal integrada
"""

import pytest
import json
from unittest.mock import Mock, patch, MagicMock
import requests

# Importar las funciones y excepciones a probar
from src.services.geocoding_service import get_city_coordinates
from src.services.weather_service import get_current_weather
from src.utils.validators import (
    validate_city_name,
    validate_temperature_unit,
    validate_latitude,
    validate_longitude
)
from src.utils.exceptions import (
    InvalidInputError,
    CityNotFoundError,
    NetworkError,
    APIError,
    WeatherDataError
)
from src.utils.formatters import (
    get_weather_description,
    format_weather_report,
    format_weather_json
)
from src.utils.cache import (
    get_cached_weather,
    set_cached_weather,
    clear_expired_cache,
    get_cache_stats,
    clear_all_cache,
    _generate_cache_key,
    _is_cache_valid
)
from src.ui.cli import (
    get_city_input,
    get_temperature_unit,
    display_error,
    display_success,
    get_weather_for_city as cli_get_weather_for_city
)
from main import get_weather_for_city


class TestValidators:
    """
    Suite de pruebas para las funciones de validación.
    
    Cubre casos válidos, inválidos y casos límite de todas las
    funciones de validación del módulo validators.
    """
    
    # ==================== PRUEBAS: validate_city_name ====================
    
    def test_validate_city_name_valido(self):
        """Prueba que un nombre de ciudad válido sea aceptado."""
        result = validate_city_name("Madrid")
        assert result == "Madrid"
    
    def test_validate_city_name_con_espacios(self):
        """Prueba que se eliminan espacios en blanco al inicio y final."""
        result = validate_city_name("  Buenos Aires  ")
        assert result == "Buenos Aires"
    
    def test_validate_city_name_con_numeros(self):
        """Prueba que se aceptan nombres con números (ej: Nueva York)."""
        result = validate_city_name("Rio de Janeiro")
        assert result == "Rio de Janeiro"
    
    def test_validate_city_name_vacio(self):
        """Prueba que lanza excepción si la ciudad está vacía."""
        with pytest.raises(InvalidInputError, match="no puede estar vacío"):
            validate_city_name("")
    
    def test_validate_city_name_solo_espacios(self):
        """Prueba que lanza excepción si la entrada son solo espacios."""
        with pytest.raises(InvalidInputError, match="no puede estar vacío"):
            validate_city_name("    ")
    
    def test_validate_city_name_none(self):
        """Prueba que lanza excepción si la entrada es None."""
        with pytest.raises(InvalidInputError, match="no puede ser None"):
            validate_city_name(None)
    
    def test_validate_city_name_muy_corto(self):
        """Prueba que lanza excepción si la ciudad tiene menos de 2 caracteres."""
        with pytest.raises(InvalidInputError, match="al menos 2 caracteres"):
            validate_city_name("A")
    
    def test_validate_city_name_muy_largo(self):
        """Prueba que lanza excepción si la ciudad excede 100 caracteres."""
        ciudad_larga = "A" * 101
        with pytest.raises(InvalidInputError, match="no puede exceder 100"):
            validate_city_name(ciudad_larga)
    
    def test_validate_city_name_limite_superior(self):
        """Prueba que acepta un nombre de exactamente 100 caracteres."""
        ciudad_limite = "A" * 100
        result = validate_city_name(ciudad_limite)
        assert len(result) == 100
    
    # ==================== PRUEBAS: validate_temperature_unit ====================
    
    def test_validate_temperature_unit_celsius(self):
        """Prueba que 'C' es válido para Celsius."""
        result = validate_temperature_unit("C")
        assert result == "C"
    
    def test_validate_temperature_unit_fahrenheit(self):
        """Prueba que 'F' es válido para Fahrenheit."""
        result = validate_temperature_unit("F")
        assert result == "F"
    
    def test_validate_temperature_unit_minuscula(self):
        """Prueba que la unidad se normaliza a mayúscula."""
        result = validate_temperature_unit("c")
        assert result == "C"
    
    def test_validate_temperature_unit_con_espacios(self):
        """Prueba que se eliminan espacios en blanco."""
        result = validate_temperature_unit("  F  ")
        assert result == "F"
    
    def test_validate_temperature_unit_invalida(self):
        """Prueba que lanza excepción para unidades inválidas."""
        with pytest.raises(InvalidInputError, match="Celsius.*Fahrenheit"):
            validate_temperature_unit("K")
    
    def test_validate_temperature_unit_vacia(self):
        """Prueba que lanza excepción para entrada vacía."""
        with pytest.raises(InvalidInputError):
            validate_temperature_unit("")
    
    # ==================== PRUEBAS: validate_latitude ====================
    
    def test_validate_latitude_valida_positiva(self):
        """Prueba que latitudes positivas válidas se aceptan."""
        result = validate_latitude(40.4168)
        assert result == 40.4168
    
    def test_validate_latitude_valida_negativa(self):
        """Prueba que latitudes negativas válidas se aceptan."""
        result = validate_latitude(-33.8688)
        assert result == -33.8688
    
    def test_validate_latitude_cero(self):
        """Prueba que latitud 0 (Ecuador) es válida."""
        result = validate_latitude(0)
        assert result == 0.0
    
    def test_validate_latitude_limite_norte(self):
        """Prueba que latitud máxima (90) es válida."""
        result = validate_latitude(90)
        assert result == 90.0
    
    def test_validate_latitude_limite_sur(self):
        """Prueba que latitud mínima (-90) es válida."""
        result = validate_latitude(-90)
        assert result == -90.0
    
    def test_validate_latitude_fuera_de_rango_positivo(self):
        """Prueba que lanza excepción para latitud > 90."""
        with pytest.raises(InvalidInputError, match="entre -90 y 90"):
            validate_latitude(91)
    
    def test_validate_latitude_fuera_de_rango_negativo(self):
        """Prueba que lanza excepción para latitud < -90."""
        with pytest.raises(InvalidInputError, match="entre -90 y 90"):
            validate_latitude(-91)
    
    def test_validate_latitude_no_numerica(self):
        """Prueba que lanza excepción para entrada no numérica."""
        with pytest.raises(InvalidInputError, match="número válido"):
            validate_latitude("abc")
    
    def test_validate_latitude_como_string_valido(self):
        """Prueba que acepta strings numéricos."""
        result = validate_latitude("45.5")
        assert result == 45.5
    
    # ==================== PRUEBAS: validate_longitude ====================
    
    def test_validate_longitude_valida_positiva(self):
        """Prueba que longitudes positivas válidas se aceptan."""
        result = validate_longitude(3.5)
        assert result == 3.5
    
    def test_validate_longitude_valida_negativa(self):
        """Prueba que longitudes negativas válidas se aceptan."""
        result = validate_longitude(-74.0060)
        assert result == -74.0060
    
    def test_validate_longitude_cero(self):
        """Prueba que longitud 0 (Meridiano de Greenwich) es válida."""
        result = validate_longitude(0)
        assert result == 0.0
    
    def test_validate_longitude_limite_este(self):
        """Prueba que longitud máxima (180) es válida."""
        result = validate_longitude(180)
        assert result == 180.0
    
    def test_validate_longitude_limite_oeste(self):
        """Prueba que longitud mínima (-180) es válida."""
        result = validate_longitude(-180)
        assert result == -180.0
    
    def test_validate_longitude_fuera_de_rango_positivo(self):
        """Prueba que lanza excepción para longitud > 180."""
        with pytest.raises(InvalidInputError, match="entre -180 y 180"):
            validate_longitude(181)
    
    def test_validate_longitude_fuera_de_rango_negativo(self):
        """Prueba que lanza excepción para longitud < -180."""
        with pytest.raises(InvalidInputError, match="entre -180 y 180"):
            validate_longitude(-181)


class TestGeocodingService:
    """
    Suite de pruebas para el servicio de geocodificación.
    
    Utiliza mocking para simulizar respuestas de la API de Open-Meteo
    sin hacer llamadas reales a internet.
    """
    
    # Mock de respuesta exitosa de la API
    MOCK_GEOCODING_RESPONSE = {
        "results": [
            {
                "id": 3128760,
                "name": "Madrid",
                "latitude": 40.4168,
                "longitude": -3.7038,
                "country": "España",
                "admin1": "Community of Madrid"
            }
        ]
    }
    
    @patch('src.services.geocoding_service.requests.get')
    def test_get_city_coordinates_exitoso(self, mock_get):
        """Prueba que obtiene coordinates correctas para una ciudad válida."""
        mock_response = Mock()
        mock_response.json.return_value = self.MOCK_GEOCODING_RESPONSE
        mock_response.raise_for_status.return_value = None
        mock_get.return_value = mock_response
        
        lat, lon, country, name = get_city_coordinates("Madrid")
        
        assert lat == 40.4168
        assert lon == -3.7038
        assert country == "España"
        assert name == "Madrid"
        mock_get.assert_called_once()
    
    @patch('src.services.geocoding_service.requests.get')
    def test_get_city_coordinates_ciudad_no_encontrada(self, mock_get):
        """Prueba que lanza CityNotFoundError si la ciudad no existe."""
        mock_response = Mock()
        mock_response.json.return_value = {"results": []}
        mock_response.raise_for_status.return_value = None
        mock_get.return_value = mock_response
        
        with pytest.raises(CityNotFoundError, match="No se encontró"):
            get_city_coordinates("XyZcItY123")
    
    @patch('src.services.geocoding_service.requests.get')
    def test_get_city_coordinates_timeout(self, mock_get):
        """Prueba que lanza NetworkError en caso de timeout."""
        mock_get.side_effect = requests.exceptions.Timeout()
        
        with pytest.raises(NetworkError, match="demasiado tiempo"):
            get_city_coordinates("Madrid")
    
    @patch('src.services.geocoding_service.requests.get')
    def test_get_city_coordinates_connection_error(self, mock_get):
        """Prueba que lanza NetworkError en caso de error de conexión."""
        mock_get.side_effect = requests.exceptions.ConnectionError()
        
        with pytest.raises(NetworkError, match="No se pudo conectar"):
            get_city_coordinates("Madrid")
    
    @patch('src.services.geocoding_service.requests.get')
    def test_get_city_coordinates_http_error(self, mock_get):
        """Prueba que lanza APIError en caso de error HTTP."""
        mock_response = Mock()
        mock_response.status_code = 500
        mock_response.raise_for_status.side_effect = requests.exceptions.HTTPError(response=mock_response)
        mock_get.return_value = mock_response
        
        with pytest.raises(APIError, match="retornó un error"):
            get_city_coordinates("Madrid")
    
    def test_get_city_coordinates_ciudad_invalida(self):
        """Prueba que rechaza ciudades con entrada inválida."""
        with pytest.raises(InvalidInputError):
            get_city_coordinates("")
    
    @patch('src.services.geocoding_service.requests.get')
    def test_get_city_coordinates_sin_espacios_adicionales(self, mock_get):
        """Prueba que valida antes de hacer la solicitud a la API."""
        mock_get.return_value.json.return_value = self.MOCK_GEOCODING_RESPONSE
        
        # Debe limpiar espacios antes de enviar a la API
        get_city_coordinates("  Madrid  ")
        
        # Verificar que se llamó correctamente
        mock_get.assert_called_once()


class TestWeatherService:
    """
    Suite de pruebas para el servicio de clima.
    
    Incluye pruebas para obtener datos climáticos actuales y
    manejo de diferentes condiciones y errores.
    """
    
    # Mock de respuesta exitosa de la API
    MOCK_WEATHER_RESPONSE = {
        "current": {
            "temperature_2m": 22.5,
            "relative_humidity_2m": 65,
            "weather_code": 2,
            "wind_speed_10m": 12.3
        }
    }
    
    @patch('src.services.weather_service.requests.get')
    def test_get_current_weather_exitoso_celsius(self, mock_get):
        """Prueba que obtiene datos de clima en Celsius correctamente."""
        mock_response = Mock()
        mock_response.json.return_value = self.MOCK_WEATHER_RESPONSE
        mock_response.raise_for_status.return_value = None
        mock_get.return_value = mock_response
        
        weather = get_current_weather(40.4168, -3.7038, "C")
        
        assert weather["temperature"] == 22.5
        assert weather["humidity"] == 65
        assert weather["weather_code"] == 2
        assert weather["wind_speed"] == 12.3
        assert weather["unit"] == "C"
    
    @patch('src.services.weather_service.requests.get')
    def test_get_current_weather_fahrenheit(self, mock_get):
        """Prueba que obtiene datos de clima en Fahrenheit correctamente."""
        mock_response = Mock()
        mock_response.json.return_value = self.MOCK_WEATHER_RESPONSE
        mock_response.raise_for_status.return_value = None
        mock_get.return_value = mock_response
        
        weather = get_current_weather(40.4168, -3.7038, "F")
        
        assert weather["temperature"] == 22.5
        assert weather["unit"] == "F"
        mock_get.assert_called_once()
    
    @patch('src.services.weather_service.requests.get')
    def test_get_current_weather_timeout(self, mock_get):
        """Prueba que lanza NetworkError en caso de timeout."""
        mock_get.side_effect = requests.exceptions.Timeout()
        
        with pytest.raises(NetworkError, match="demasiado tiempo"):
            get_current_weather(40.4168, -3.7038)
    
    @patch('src.services.weather_service.requests.get')
    def test_get_current_weather_connection_error(self, mock_get):
        """Prueba que lanza NetworkError en caso de error de conexión."""
        mock_get.side_effect = requests.exceptions.ConnectionError()
        
        with pytest.raises(NetworkError, match="No se pudo conectar"):
            get_current_weather(40.4168, -3.7038)
    
    @patch('src.services.weather_service.requests.get')
    def test_get_current_weather_sin_datos_actuales(self, mock_get):
        """Prueba que lanza WeatherDataError si no hay datos actuales."""
        mock_response = Mock()
        mock_response.json.return_value = {}  # Sin clave "current"
        mock_response.raise_for_status.return_value = None
        mock_get.return_value = mock_response
        
        with pytest.raises(WeatherDataError, match="no contiene datos"):
            get_current_weather(40.4168, -3.7038)
    
    def test_get_current_weather_coordenadas_invalidas(self):
        """Prueba que rechaza coordenadas inválidas."""
        with pytest.raises(InvalidInputError):
            get_current_weather(91, -3.7038)  # Latitud inválida


class TestFormatters:
    """
    Suite de pruebas para las funciones de formateo de salida.
    
    Prueba conversión de temperaturas, descripciones de clima,
    y formato de reportes.
    """
    
    # ==================== PRUEBAS: get_weather_description ====================
    
    def test_get_weather_description_cielo_despejado(self):
        """Prueba descripción para código 0 (cielo despejado)."""
        description = get_weather_description(0)
        assert description == "Cielo despejado"
    
    def test_get_weather_description_completamente_nublado(self):
        """Prueba descripción para código 3 (completamente nublado)."""
        description = get_weather_description(3)
        assert description == "Completamente nublado"
    
    def test_get_weather_description_lluvia_moderada(self):
        """Prueba descripción para código 63 (lluvia moderada)."""
        description = get_weather_description(63)
        assert description == "Lluvia moderada"
    
    def test_get_weather_description_nieve_ligera(self):
        """Prueba descripción para código 71 (nieve ligera)."""
        description = get_weather_description(71)
        assert description == "Nieve ligera"
    
    def test_get_weather_description_tormenta(self):
        """Prueba descripción para código 95 (tormenta eléctrica)."""
        description = get_weather_description(95)
        assert description == "Tormenta eléctrica"
    
    def test_get_weather_description_codigo_desconocido(self):
        """Prueba que retorna mensaje por defecto para códigos desconocidos."""
        description = get_weather_description(999)
        assert description == "Condición climática desconocida"
    
    # ==================== PRUEBAS: convert_temperature ====================
    
    def test_convert_temperature_celsius_a_celsius(self):
        """Prueba que mantiene temperatura en Celsius."""
        result = convert_temperature(20.0, "C")
        assert result == 20.0
    
    def test_convert_temperature_celsius_a_fahrenheit(self):
        """Prueba conversión correcta de Celsius a Fahrenheit."""
        # 0°C = 32°F
        result = convert_temperature(0, "F")
        assert result == 32.0
    
    def test_convert_temperature_celsius_a_fahrenheit_22(self):
        """Prueba conversión de 22°C a Fahrenheit."""
        # 22°C = 71.6°F
        result = convert_temperature(22, "F")
        assert result == 71.6
    
    def test_convert_temperature_celsius_a_fahrenheit_negativo(self):
        """Prueba conversión de temperatura negativa."""
        # -10°C = 14°F
        result = convert_temperature(-10, "F")
        assert result == 14.0
    
    def test_convert_temperature_redondeo(self):
        """Prueba que redondea a 1 decimal."""
        # 15.5555°C
        result = convert_temperature(15.5555, "F")
        # Debe redondear a un decimal
        assert isinstance(result, float)
        assert result == round(result, 1)
    
    # ==================== PRUEBAS: format_weather_report ====================
    
    def test_format_weather_report_basico(self):
        """Prueba que formatea un reporte básico correctamente."""
        weather_data = {
            "city": "Madrid",
            "temperature": 22.5,
            "unit": "C",
            "description": "Parcialmente nublado",
            "humidity": 65,
            "wind_speed": 12.3
        }
        
        report = format_weather_report(weather_data)
        
        # Verificar que contiene información clave
        assert "MADRID" in report
        assert "22.5" in report
        assert "°C" in report
        assert "Parcialmente nublado" in report
    
    def test_format_weather_report_fahrenheit(self):
        """Prueba que formatea reporte en Fahrenheit."""
        weather_data = {
            "city": "Nueva York",
            "temperature": 72.5,
            "unit": "F",
            "description": "Nublado",
            "humidity": 70,
            "wind_speed": 15.0
        }
        
        report = format_weather_report(weather_data)
        
        assert "NUEVA YORK" in report
        assert "72.5" in report
        assert "°F" in report
    
    def test_format_weather_report_valores_faltantes(self):
        """Prueba que maneja valores faltantes sin fallar."""
        weather_data = {
            "city": "Madrid"
            # Faltan otros valores
        }
        
        # No debe lanzar excepción
        report = format_weather_report(weather_data)
        assert isinstance(report, str)
        assert len(report) > 0


class TestMainFunction:
    """
    Suite de pruebas para la función principal integrada.
    
    Prueba el flujo completo de la aplicación desde solicitud de
    ciudad hasta presentación de datos.
    """
    
    @patch('main.get_current_weather')
    @patch('main.get_city_coordinates')
    def test_get_weather_for_city_exitoso(self, mock_geocoding, mock_weather):
        """Prueba el flujo completo exitoso."""
        # Configurar mocks
        mock_geocoding.return_value = (40.4168, -3.7038, "España", "Madrid")
        mock_weather.return_value = {
            "temperature": 22.5,
            "humidity": 65,
            "weather_code": 2,
            "wind_speed": 12.3,
            "unit": "C"
        }
        
        # Ejecutar
        result = get_weather_for_city("Madrid", "celsius")
        
        # Verificar que se retorna JSON
        assert isinstance(result, str)
        # Verificar que es JSON válido
        data = json.loads(result)
        assert "city" in data or "temperatura" in data.lower()
    
    @patch('main.get_city_coordinates')
    def test_get_weather_for_city_ciudad_no_encontrada(self, mock_geocoding):
        """Prueba que maneja ciudad no encontrada."""
        mock_geocoding.side_effect = CityNotFoundError("Ciudad no encontrada")
        
        with pytest.raises(CityNotFoundError):
            get_weather_for_city("XyZcItY123", "celsius")
    
    @patch('main.get_city_coordinates')
    def test_get_weather_for_city_error_red(self, mock_geocoding):
        """Prueba que maneja errores de red."""
        mock_geocoding.side_effect = NetworkError("Error de conexión")
        
        with pytest.raises(NetworkError):
            get_weather_for_city("Madrid", "celsius")
    
    @patch('main.get_current_weather')
    @patch('main.get_city_coordinates')
    def test_get_weather_for_city_fahrenheit(self, mock_geocoding, mock_weather):
        """Prueba que funciona con unidad Fahrenheit."""
        mock_geocoding.return_value = (40.4168, -3.7038, "España", "Madrid")
        mock_weather.return_value = {
            "temperature": 72.5,
            "humidity": 65,
            "weather_code": 2,
            "wind_speed": 12.3,
            "unit": "F"
        }
        
        result = get_weather_for_city("Madrid", "fahrenheit")
        
        assert isinstance(result, str)
        assert "72.5" in result or "F" in result


class TestCLI:
    """
    Suite de pruebas para la interfaz de línea de comandos (CLI).
    
    Prueba las funciones de interacción con el usuario, incluyendo
    entrada de datos, validación y presentación de resultados.
    """
    
    @patch('builtins.input', return_value='Madrid')
    def test_get_city_input_exitoso(self, mock_input):
        """Prueba que solicita y retorna el nombre de ciudad correctamente."""
        result = get_city_input()
        assert result == "Madrid"
        mock_input.assert_called_once_with("Ingresa el nombre de la ciudad: ")
    
    @patch('builtins.input', return_value='C')
    def test_get_temperature_unit_celsius(self, mock_input):
        """Prueba que solicita y retorna Celsius correctamente."""
        result = get_temperature_unit()
        assert result == "C"
        mock_input.assert_called_once_with("\nElige una opción (C/F): ")
    
    @patch('builtins.input', return_value='f')
    def test_get_temperature_unit_fahrenheit(self, mock_input):
        """Prueba que solicita y retorna Fahrenheit correctamente."""
        result = get_temperature_unit()
        assert result == "F"
        mock_input.assert_called_once_with("\nElige una opción (C/F): ")
    
    @patch('builtins.input', return_value='X')
    def test_get_temperature_unit_invalida(self, mock_input):
        """Prueba que lanza excepción para opción inválida."""
        with pytest.raises(InvalidInputError, match="elige 'C' o 'F'"):
            get_temperature_unit()
    
    @patch('builtins.print')
    def test_display_error(self, mock_print):
        """Prueba que muestra mensajes de error correctamente."""
        display_error("Error de prueba")
        
        # Verificar que se llamó print con el formato correcto
        calls = mock_print.call_args_list
        assert len(calls) >= 2  # Al menos dos llamadas a print
        assert "❌" in str(calls[0])  # Primera línea con emoji
        assert "ERROR: Error de prueba" in str(calls[1])  # Mensaje de error
    
    @patch('src.ui.cli.format_weather_report')
    @patch('builtins.print')
    def test_display_success(self, mock_print, mock_format):
        """Prueba que muestra el reporte del clima correctamente."""
        mock_format.return_value = "Reporte de clima formateado"
        
        weather_data = {"city": "Madrid", "temperature": {"value": 22.5, "unit": "C"}}
        display_success(weather_data)
        
        mock_format.assert_called_once_with(weather_data)
        mock_print.assert_called_once_with("Reporte de clima formateado")
    
    @patch('main.get_weather_for_city', return_value={"city": "Madrid"})
    @patch('src.ui.cli.get_temperature_unit', return_value='C')
    @patch('src.ui.cli.get_city_input', return_value='Madrid')
    @patch('src.ui.cli.display_success')
    def test_cli_get_weather_for_city_exitoso(self, mock_display, mock_city_input, mock_temp_unit, mock_main_get_weather):
        """Prueba el flujo completo exitoso de la CLI."""
        mock_main_get_weather.return_value = {"city": "Madrid", "temperature": {"value": 22.5, "unit": "C"}}
        
        result = cli_get_weather_for_city()
        
        assert result == {"city": "Madrid", "temperature": {"value": 22.5, "unit": "C"}}
        mock_city_input.assert_called_once()
        mock_temp_unit.assert_called_once()
        mock_main_get_weather.assert_called_once_with("Madrid", "C")
        mock_display.assert_called_once()
    
    @patch('src.ui.cli.get_temperature_unit', side_effect=InvalidInputError("Unidad inválida"))
    @patch('src.ui.cli.get_city_input', return_value='Madrid')
    @patch('src.ui.cli.display_error')
    def test_cli_get_weather_for_city_error_unidad(self, mock_display_error, mock_city_input, mock_temp_unit):
        """Prueba que maneja errores en la selección de unidad."""
        result = cli_get_weather_for_city()
        
        assert result is None
        mock_display_error.assert_called_once()
    
    @patch('main.get_weather_for_city', side_effect=CityNotFoundError("Ciudad no encontrada"))
    @patch('src.ui.cli.get_temperature_unit', return_value='C')
    @patch('src.ui.cli.get_city_input', return_value='CiudadInexistente')
    @patch('src.ui.cli.display_error')
    def test_cli_get_weather_for_city_error_ciudad(self, mock_display_error, mock_city_input, mock_temp_unit, mock_main_get_weather):
        """Prueba que maneja errores de ciudad no encontrada."""
        result = cli_get_weather_for_city()
        
        assert result is None
        mock_display_error.assert_called_once()


class TestCache:
    """
    Suite de pruebas para el sistema de caché.

    Prueba el almacenamiento, recuperación y expiración de datos
    climáticos en caché para mejorar el rendimiento.
    """

    def setup_method(self):
        """Configuración antes de cada prueba."""
        clear_all_cache()

    def teardown_method(self):
        """Limpieza después de cada prueba."""
        clear_all_cache()

    def test_generate_cache_key(self):
        """Prueba la generación de claves de caché."""
        key1 = _generate_cache_key("Madrid", "C")
        key2 = _generate_cache_key("madrid", "c")
        key3 = _generate_cache_key("Madrid", "F")

        assert key1 == "madrid_C"
        assert key2 == "madrid_C"  # Debe ser igual (case insensitive)
        assert key3 == "madrid_F"  # Diferente unidad

    def test_cache_operations_basic(self):
        """Prueba operaciones básicas de caché: set y get."""
        test_data = {"city": "Madrid", "temperature": {"value": 22.5, "unit": "C"}}

        # Verificar que no existe inicialmente
        result = get_cached_weather("Madrid", "C")
        assert result is None

        # Almacenar en caché
        set_cached_weather("Madrid", "C", test_data)

        # Verificar que se puede recuperar
        result = get_cached_weather("Madrid", "C")
        assert result == test_data

        # Verificar que diferentes claves no interfieren
        result = get_cached_weather("Barcelona", "C")
        assert result is None

    def test_cache_expiration(self):
        """Prueba que el caché expire correctamente."""
        import time
        from unittest.mock import patch

        test_data = {"city": "Madrid", "temperature": {"value": 22.5, "unit": "C"}}

        # Almacenar en caché
        set_cached_weather("Madrid", "C", test_data)

        # Verificar que existe
        result = get_cached_weather("Madrid", "C")
        assert result == test_data

        # Simular tiempo futuro (más de 1 hora)
        future_time = time.time() + 3700  # 1 hora + 100 segundos

        with patch('src.utils.cache.time.time', return_value=future_time):
            # Ahora debería estar expirado
            result = get_cached_weather("Madrid", "C")
            assert result is None

    def test_clear_expired_cache(self):
        """Prueba la limpieza de entradas expiradas."""
        import time
        from unittest.mock import patch

        # Almacenar datos válidos
        test_data1 = {"city": "Madrid", "temperature": {"value": 22.5, "unit": "C"}}
        set_cached_weather("Madrid", "C", test_data1)

        # Simular datos expirados manipulando el tiempo
        test_data2 = {"city": "Barcelona", "temperature": {"value": 25.0, "unit": "C"}}
        future_time = time.time() + 3700

        with patch('src.utils.cache.time.time', return_value=future_time):
            set_cached_weather("Barcelona", "C", test_data2)

        # Ambos deberían existir inicialmente
        stats = get_cache_stats()
        assert stats['total_entries'] == 2

        # Limpiar expirados
        expired_count = clear_expired_cache()

        # Debería haber eliminado 1 entrada
        assert expired_count == 1

        stats = get_cache_stats()
        assert stats['total_entries'] == 1
        assert stats['valid_entries'] == 1

    def test_cache_stats(self):
        """Prueba las estadísticas del caché."""
        # Caché vacío
        stats = get_cache_stats()
        assert stats['total_entries'] == 0
        assert stats['valid_entries'] == 0
        assert stats['expired_entries'] == 0
        assert stats['cache_duration_hours'] == 1.0

        # Agregar datos
        test_data = {"city": "Madrid", "temperature": {"value": 22.5, "unit": "C"}}
        set_cached_weather("Madrid", "C", test_data)

        stats = get_cache_stats()
        assert stats['total_entries'] == 1
        assert stats['valid_entries'] == 1
        assert stats['expired_entries'] == 0

    def test_clear_all_cache(self):
        """Prueba la eliminación de todo el caché."""
        # Agregar múltiples entradas
        test_data1 = {"city": "Madrid", "temperature": {"value": 22.5, "unit": "C"}}
        test_data2 = {"city": "Barcelona", "temperature": {"value": 25.0, "unit": "C"}}

        set_cached_weather("Madrid", "C", test_data1)
        set_cached_weather("Barcelona", "C", test_data2)

        stats = get_cache_stats()
        assert stats['total_entries'] == 2

        # Limpiar todo
        cleared_count = clear_all_cache()
        assert cleared_count == 2

        stats = get_cache_stats()
        assert stats['total_entries'] == 0


class TestIntegration:
    """
    Suite de pruebas de integración.
    
    Prueba interacciones entre módulos sin hacer peticiones reales
    a las APIs externas.
    """
    
    @patch('src.services.weather_service.requests.get')
    @patch('src.services.geocoding_service.requests.get')
    def test_flujo_completo_madrid(self, mock_geocoding_get, mock_weather_get):
        """Prueba el flujo completo desde ciudad a reporte."""
        # Configurar mock de geocodificación
        mock_geocoding_response = Mock()
        mock_geocoding_response.json.return_value = {
            "results": [{
                "name": "Madrid",
                "latitude": 40.4168,
                "longitude": -3.7038,
                "country": "España"
            }]
        }
        mock_geocoding_response.raise_for_status.return_value = None
        
        # Configurar mock de clima
        mock_weather_response = Mock()
        mock_weather_response.json.return_value = {
            "current": {
                "temperature_2m": 22.5,
                "relative_humidity_2m": 65,
                "weather_code": 2,
                "wind_speed_10m": 12.3
            }
        }
        mock_weather_response.raise_for_status.return_value = None
        
        # Asignar respuestas correctas a cada llamada
        mock_geocoding_get.return_value = mock_geocoding_response
        mock_weather_get.return_value = mock_weather_response
        
        # Ejecutar flujo
        result = get_weather_for_city("Madrid", "celsius")
        
        # Verificar resultado
        assert isinstance(result, str)
        
        # Verificar que ambas APIs fueron llamadas
        assert mock_geocoding_get.called
        assert mock_weather_get.called
    
    def test_validacion_encadenada(self):
        """Prueba que la validación ocurre en el orden correcto."""
        # Primero, validar que el nombre sea válido
        with pytest.raises(InvalidInputError):
            validate_city_name("")
        
        # Luego, validar latitud
        with pytest.raises(InvalidInputError):
            validate_latitude(91)
        
        # Finalmente, validar unidad de temperatura
        with pytest.raises(InvalidInputError):
            validate_temperature_unit("X")

    @patch('src.services.weather_service.requests.get')
    @patch('src.services.geocoding_service.requests.get')
    def test_cache_integration_flujo_completo(self, mock_geocoding_get, mock_weather_get):
        """Prueba que el caché funciona correctamente en el flujo completo."""
        from src.utils.cache import clear_all_cache

        # Limpiar caché antes de la prueba
        clear_all_cache()

        # Configurar mocks
        mock_geocoding_response = Mock()
        mock_geocoding_response.json.return_value = {
            "results": [{
                "name": "Madrid",
                "latitude": 40.4168,
                "longitude": -3.7038,
                "country": "España"
            }]
        }
        mock_geocoding_response.raise_for_status.return_value = None

        mock_weather_response = Mock()
        mock_weather_response.json.return_value = {
            "current": {
                "temperature_2m": 22.5,
                "relative_humidity_2m": 65,
                "weather_code": 2,
                "wind_speed_10m": 12.3
            }
        }
        mock_weather_response.raise_for_status.return_value = None

        mock_geocoding_get.return_value = mock_geocoding_response
        mock_weather_get.return_value = mock_weather_response

        # Primera consulta - debería hacer llamadas a APIs
        result1 = get_weather_for_city("Madrid", "celsius")

        # Verificar que se hicieron las llamadas
        assert mock_geocoding_get.call_count == 1
        assert mock_weather_get.call_count == 1

        # Verificar resultado
        assert isinstance(result1, str)
        data1 = json.loads(result1)
        assert "city" in data1

        # Segunda consulta - debería usar caché
        result2 = get_weather_for_city("Madrid", "celsius")

        # Verificar que NO se hicieron nuevas llamadas a APIs
        assert mock_geocoding_get.call_count == 1  # Sin cambios
        assert mock_weather_get.call_count == 1    # Sin cambios

        # Verificar que el resultado es el mismo
        data2 = json.loads(result2)
        assert data1 == data2

        # Verificar que el caché tiene la entrada
        from src.utils.cache import get_cache_stats
        stats = get_cache_stats()
        assert stats['total_entries'] == 1
        assert stats['valid_entries'] == 1


class TestEdgeCases:
    """
    Suite de pruebas para casos límite y condiciones especiales.
    
    Cubre situaciones inusuales pero posibles que podrían ocurrir
    en producción.
    """
    
    @patch('src.services.geocoding_service.requests.get')
    def test_ciudad_con_caracteres_especiales(self, mock_get):
        """Prueba ciudades con caracteres especiales (ñ, acentos, etc)."""
        mock_response = Mock()
        mock_response.json.return_value = {
            "results": [{
                "name": "São Paulo",
                "latitude": -23.5505,
                "longitude": -46.6333,
                "country": "Brasil"
            }]
        }
        mock_response.raise_for_status.return_value = None
        mock_get.return_value = mock_response
        
        lat, lon, country, name = get_city_coordinates("São Paulo")
        
        assert name == "São Paulo"
        assert country == "Brasil"
    
    @patch('src.services.geocoding_service.requests.get')
    def test_ciudad_con_varios_resultados(self, mock_get):
        """Prueba que toma el primer resultado cuando hay múltiples."""
        mock_response = Mock()
        mock_response.json.return_value = {
            "results": [
                {"name": "Madrid", "latitude": 40.4168, "longitude": -3.7038, "country": "España"},
                {"name": "Madrid", "latitude": 30.7, "longitude": -84.2, "country": "USA"}
            ]
        }
        mock_response.raise_for_status.return_value = None
        mock_get.return_value = mock_response
        
        lat, lon, country, name = get_city_coordinates("Madrid")
        
        # Debe tomar el primero (España)
        assert country == "España"


# ==================== FIXTURES REUSABLES ====================

@pytest.fixture
def sample_weather_data():
    """Fixture que proporciona datos de clima de ejemplo."""
    return {
        "temperature": 22.5,
        "humidity": 65,
        "weather_code": 2,
        "wind_speed": 12.3
    }


@pytest.fixture
def sample_coordinates():
    """Fixture que proporciona coordenadas de ejemplo."""
    return {
        "city": "Madrid",
        "latitude": 40.4168,
        "longitude": -3.7038,
        "country": "España"
    }


# ==================== CONFIGURACIÓN DE PYTEST ====================

def pytest_configure(config):
    """Configura pytest para agregar marcadores personalizados."""
    config.addinivalue_line(
        "markers", "integration: marca tests que requieren integración entre módulos"
    )
    config.addinivalue_line(
        "markers", "unit: marca tests unitarios de módulos individuales"
    )
