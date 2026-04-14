# 🌤️ Weather App - Aplicación de Clima

Una aplicación modular y escalable para consultar el clima usando las APIs de **Open-Meteo**. Desarrollada siguiendo buenas prácticas de Python con arquitectura limpia, manejo robusto de errores y pruebas unitarias completas.

## 🎯 Características

- ✅ Búsqueda de ubicaciones por nombre de ciudad
- ✅ Obtención de datos actuales de clima (temperatura, humedad, velocidad del viento)
- ✅ Sistema de caché inteligente (1 hora de duración)
- ✅ Soporte para unidades Celsius y Fahrenheit
- ✅ Descripción detallada de condiciones climáticas
- ✅ Salida estructurada en formato JSON
- ✅ Manejo robusto de errores (ciudades inválidas, problemas de conexión)
- ✅ Validación de coordenadas geográficas
- ✅ Arquitectura modular y escalable
- ✅ Código bien documentado con comentarios explicativos
- ✅ Suite completa de pruebas unitarias con pytest

## 📊 Estructura del Proyecto

```
weatherApp/
├── README.md                          # Esta documentación
├── requirements.txt                   # Dependencias de Python
│
├── app/
│   ├── main.py                        # Función principal get_weather_for_city()
│   ├── config.py                      # Configuración centralizada
│   │
│   ├── src/
│   │   ├── __init__.py
│   │   │
│   │   ├── models/                    # Modelos de datos
│   │   │   ├── __init__.py
│   │   │   └── weather.py             # Dataclasses del clima
│   │   │
│   │   ├── services/                  # Servicios de APIs
│   │   │   ├── __init__.py
│   │   │   ├── geocoding_service.py   # API de geocodificación
│   │   │   └── weather_service.py     # API de clima
│   │   │
│   │   └── utils/                     # Utilidades compartidas
│   │       ├── __init__.py │   │       ├── cache.py              # Sistema de caché inteligente│   │       ├── exceptions.py          # Excepciones personalizadas
│   │       ├── validators.py          # Validadores de entrada
│   │       └── formatters.py          # Formateadores de salida
│   │
│   └── test/                          # Suite de pruebas
│       ├── __init__.py
│       ├── conftest.py                # Configuración de pytest
│       └── test_weather_app.py        # Pruebas unitarias
```
│       ├── __init__.py
│       └── test_weather_app.py        # Pruebas unitarias con pytest
```

## 🚀 Instalación

### Requisitos Previos
- Python 3.8 o superior
- pip (gestor de paquetes de Python)

### Pasos de Instalación

1. **Clonar o descargar el proyecto**
```bash
cd weatherApp
```

2. **Crear un entorno virtual (recomendado)**
```bash
# En Windows
python -m venv venv
venv\Scripts\activate

# En macOS/Linux
python3 -m venv venv
source venv/bin/activate
```

3. **Instalar dependencias**
```bash
pip install -r requirements.txt
```

## 💻 Uso

### Función Principal

La aplicación se basa en la función `get_weather_for_city()` que permite consultar el clima de cualquier ciudad del mundo.

```python
from app.main import get_weather_for_city

# Obtener clima en Celsius (por defecto)
resultado = get_weather_for_city("Madrid")
print(resultado)

# Obtener clima en Fahrenheit
resultado = get_weather_for_city("Nueva York", "F")
print(resultado)
```

### Flujo de Funcionamiento

1. **Validación**: Se valida el nombre de la ciudad y la unidad de temperatura
2. **Verificación de caché**: Se consulta si existen datos válidos en caché (1 hora)
3. **Geocodificación**: Si no hay caché, se consulta la API de Open-Meteo para coordenadas
4. **Clima**: Se obtienen los datos climáticos actuales usando las coordenadas
5. **Almacenamiento**: Los resultados se guardan en caché para futuras consultas
6. **Formateo**: Los datos se estructuran en formato JSON para fácil procesamiento

### Sistema de Caché Inteligente

La aplicación incluye un sistema de caché inteligente que almacena los resultados durante 1 hora:

- **Beneficios**: Reduce llamadas a APIs externas y mejora el rendimiento
- **Duración**: Los datos se mantienen válidos por 1 hora
- **Claves**: Combinación de ciudad + unidad de temperatura
- **Thread-safe**: Soporta acceso concurrente seguro

```python
# Primera consulta - hace llamadas a APIs
resultado1 = get_weather_for_city("Madrid", "C")  # Llama a APIs

# Segunda consulta (dentro de 1 hora) - usa caché
resultado2 = get_weather_for_city("Madrid", "C")  # Usa caché, más rápido
```

### Ejemplo de Salida

```json
{
  "city": "Madrid",
  "temperature": {
    "value": 22.5,
    "unit": "C"
  },
  "description": "Parcialmente nublado",
  "humidity": 65,
  "wind_speed_kmh": 12.3,
  "coordinates": {
    "latitude": 40.4168,
    "longitude": -3.7038
  }
}
```

### Reporte Amigable

Además del JSON, la aplicación puede generar un reporte formateado:

```
==================================================
🌍 CLIMA EN MADRID
==================================================

🌡️  Temperatura: 22.5°C
☁️  Condición: Parcialmente nublado
💧 Humedad: 65%
💨 Velocidad del viento: 12.3 km/h

==================================================
```

## 🧪 Pruebas Unitarias

### Ejecutar Todas las Pruebas

```bash
# Ejecutar con salida detallada
pytest app/test/test_weather_app.py -v

# Ejecutar con cobertura de código
pytest app/test/test_weather_app.py --cov=app --cov-report=html

# Ejecutar pruebas específicas
pytest app/test/test_weather_app.py::TestValidators -v
```

### Cobertura de Pruebas

La suite de pruebas incluye:

- ✅ **Validadores**: 15+ casos de prueba
  - Validación de nombres de ciudad
  - Validación de unidades de temperatura
  - Validación de coordenadas geográficas

- ✅ **Formateadores**: 10+ casos de prueba
  - Conversión de temperaturas
  - Mapeo de códigos climáticos
  - Formateo de salida

- ✅ **Servicios**: 15+ casos de prueba
  - Geocodificación exitosa y errores
  - Obtención de clima exitosa y errores
  - Manejo de conexión e timeout

- ✅ **Integración**: Pruebas del flujo completo
  - Desde búsqueda de ciudad hasta obtención de clima

- ✅ **Parametrizadas**: Validación exhaustiva con múltiples valores

**Total: 40+ pruebas unitarias**

## 🏗️ Arquitectura y Diseño

### Principios Aplicados

1. **Separación de Responsabilidades**
   - Cada módulo tiene una única responsabilidad clara
   - Servicios independientes para geocodificación y clima

2. **Modularidad**
   - Fácil de mantener, testear y extender
   - Cada componente puede usarse independientemente

3. **Manejo Robusto de Errores**
   - Excepciones personalizadas para diferentes tipos de error
   - Mensajes claros y útiles para el usuario

4. **Validación de Entrada**
   - Validación exhaustiva de todos los inputs
   - Prevención de errores en tiempo de ejecución

5. **Type Hints**
   - Código tipado para mejor legibilidad y autocompletado
   - Facilita la detección de errores

### Módulos Principales

#### `main.py`
Contiene la función principal `get_weather_for_city()` que coordina todo el flujo de obtención de datos climáticos.

#### `config.py`
Configuración centralizada de URLs de APIs, constantes y parámetros de configuración.

#### `models/weather.py`
Define estructuras de datos tipadas para representar información del clima de forma segura.

#### `services/`
- **geocoding_service.py**: Maneja la comunicación con la API de geocodificación de Open-Meteo
- **weather_service.py**: Maneja la comunicación con la API de pronóstico del clima

#### `utils/`
- **exceptions.py**: Define excepciones personalizadas para diferentes tipos de error
- **validators.py**: Funciones de validación para entrada de usuario y coordenadas
- **formatters.py**: Formateo de datos climáticos y generación de reportes amigables

## 📚 Funciones Principales

### `main.get_weather_for_city(city_name, temperature_unit='C')`
Función principal que coordina la obtención del clima para una ciudad específica.

```python
from app.main import get_weather_for_city

# Parámetros:
# - city_name: Nombre de la ciudad (str)
# - temperature_unit: 'C' para Celsius o 'F' para Fahrenheit (opcional)

resultado = get_weather_for_city("Barcelona", "C")
# Retorna: JSON con datos del clima
```

### `services.geocoding_service.get_city_coordinates(city_name)`
Obtiene las coordenadas geográficas de una ciudad usando la API de geocodificación.

```python
from app.src.services import get_city_coordinates

lat, lon, country, name = get_city_coordinates("Madrid")
# Retorna: (40.4168, -3.7038, "España", "Madrid")
```

### `services.weather_service.get_current_weather(latitude, longitude, unit)`
Obtiene la información climática actual para unas coordenadas específicas.

```python
from app.src.services import get_current_weather

weather = get_current_weather(40.4168, -3.7038, "C")
# Retorna: {
#     "temperature": 22.5,
#     "humidity": 65,
#     "weather_code": 2,
#     "wind_speed": 12.3,
#     "unit": "C"
# }
```

### Funciones de Utilidades

```python
from app.src.utils import validate_city_name, format_weather_report

# Validar nombre de ciudad
ciudad_valida = validate_city_name("  Barcelona  ")  # "Barcelona"

# Formatear reporte de clima
reporte = format_weather_report(datos_clima)
```

### Funciones de Caché

```python
from app.src.utils import get_cached_weather, set_cached_weather, get_cache_stats

# Verificar si hay datos en caché
datos_cache = get_cached_weather("Madrid", "C")
if datos_cache:
    print("Usando datos del caché")
else:
    print("No hay datos en caché")

# Obtener estadísticas del caché
stats = get_cache_stats()
print(f"Entradas en caché: {stats['total_entries']}")
print(f"Entradas válidas: {stats['valid_entries']}")
```

## 🔍 Manejo de Errores

La aplicación maneja elegantemente múltiples tipos de errores:

### Errores de Validación
- `InvalidInputError`: Ciudad con nombre inválido, muy corto o muy largo
- `InvalidInputError`: Unidad de temperatura no válida (no es 'C' o 'F')

### Errores de Geocodificación
- `CityNotFoundError`: Ciudad no encontrada en la API de Open-Meteo
- `APIError`: Error en la respuesta de la API de geocodificación
- `NetworkError`: Problemas de conectividad o timeout en geocodificación

### Errores de Clima
- `WeatherDataError`: La API no retorna datos climáticos válidos
- `NetworkError`: Fallo de conexión con la API de clima
- `APIError`: Error HTTP en la consulta de clima

Todos los errores incluyen mensajes descriptivos en español para facilitar la comprensión del usuario.

## ✨ Funcionalidades

- **Búsqueda por Ciudad**: Ingresa el nombre de cualquier ciudad del mundo
- **Temperatura**: Obtén la temperatura actual en Celsius o Fahrenheit
- **Descripción del Clima**: Condiciones climáticas detalladas (soleado, nublado, lluvia, etc.)
- **Velocidad del Viento**: Información sobre la velocidad del viento en km/h
- **Humedad**: Porcentaje de humedad relativa del aire
- **Coordenadas Geográficas**: Latitud y longitud de la ubicación consultada
- **Validación de Entrada**: Verificación de nombres de ciudad y unidades de temperatura
- **Manejo de Errores**: Tratamiento robusto de ciudades inválidas y problemas de conexión
- **Formato JSON**: Salida estructurada para fácil integración con otras aplicaciones
- **Reportes Amigables**: Formateo legible para usuarios finales

## 🚀 Mejoras Futuras

- **Pronóstico Extendido**: Obtener clima para los próximos días
- **Múltiples Ubicaciones**: Consultar clima de varias ciudades simultáneamente
- **Alertas Meteorológicas**: Notificaciones de condiciones climáticas extremas
- **Historial de Consultas**: Guardar y recuperar búsquedas anteriores
- **Mapas Interactivos**: Visualización geográfica de datos climáticos
- **Unidades Adicionales**: Soporte para más sistemas de medición
- **Caché de Datos**: Almacenamiento temporal para reducir llamadas a APIs
- **API REST**: Exponer funcionalidad como servicio web
- **Base de Datos**: Persistencia de datos históricos
- **Interfaz Web**: Dashboard interactivo para consultas avanzadas

### Agregar una Nueva Función

1. **Crear o extender servicios** en `services/`
2. **Agregar validadores** en `utils/validators.py` si es necesario
3. **Actualizar excepciones** en `utils/exceptions.py` para nuevos tipos de error
4. **Escribir pruebas** correspondientes en `test/test_weather_app.py`
5. **Integrar en main.py** actualizando la función principal

### Ejemplo: Agregar Pronóstico de Múltiples Días

```python
# 1. Extender weather_service.py
def get_forecast(latitude, longitude, days=7):
    """Obtiene pronóstico de múltiples días."""
    # Implementación usando Open-Meteo Forecast API
    pass

# 2. Agregar pruebas en test_weather_app.py
def test_get_forecast_success():
    """Prueba obtención de pronóstico extendido."""
    # Pruebas con mocking
    pass

# 3. Integrar en main.py
def get_weather_forecast(city_name, days=7):
    """Función de alto nivel para pronóstico extendido."""
    # Coordinar geocodificación + pronóstico
    pass
```

## 📦 Dependencias

- **requests**: Para realizar solicitudes HTTP a las APIs
- **pytest**: Para pruebas unitarias
- **pytest-cov**: Para cobertura de código
- **python-dotenv**: Para manejo de variables de entorno

Ver `requirements.txt` para versiones específicas.

## 🌐 APIs Utilizadas

### Open-Meteo Geocoding API
- URL: `https://geocoding-api.open-meteo.com/v1/search`
- Propósito: Convertir nombres de ciudades en coordenadas
- Documentación: https://open-meteo.com/en/docs/geocoding-api

### Open-Meteo Weather Forecast API
- URL: `https://api.open-meteo.com/v1/forecast`
- Propósito: Obtener datos climáticos actuales
- Documentación: https://open-meteo.com/en/docs

**Ventajas de Open-Meteo:**
- ✅ Sin necesidad de API key
- ✅ Datos precisos y actualizados
- ✅ Múltiples variables disponibles
- ✅ Rápido y confiable
- ✅ Licencia de datos abiertos

## 💡 Buenas Prácticas Aplicadas

1. ✅ **Código Limpio**: Nombres descriptivos, funciones pequeñas
2. ✅ **DRY**: Don't Repeat Yourself - evitar duplicación
3. ✅ **SOLID**: Principios de diseño orientado a objetos
4. ✅ **Type Hints**: Tipado estático para mayor seguridad
5. ✅ **Documentación**: Docstrings en todas las funciones
6. ✅ **Comentarios**: Explicación de lógica compleja
7. ✅ **Validación**: Input validation exhaustivo
8. ✅ **Manejo de Errores**: Excepciones específicas y mensajes útiles
9. ✅ **Testing**: Cobertura completa con pytest
10. ✅ **Modularidad**: Fácil de mantener y extender

## 📝 Licencia

Este proyecto es de código abierto y está disponible bajo la [Licencia MIT](LICENSE).

### Derechos y Permisos
- ✅ **Uso comercial**: Permitido sin restricciones
- ✅ **Modificación**: Puedes modificar el código
- ✅ **Distribución**: Puedes distribuir copias
- ✅ **Uso privado**: Sin limitaciones
- ⚠️ **Atribución**: Debes mantener el aviso de copyright y la declaración de licencia

### APIs Externas
- **Open-Meteo**: Datos climáticos con licencia de código abierto
- **Sin restricciones**: No requiere API key ni tiene límites de uso

## 🤝 Contribuciones

Las contribuciones son bienvenidas. Para cambios significativos, por favor abre un issue primero para discutir los cambios propuestos.

## 📧 Soporte

Si encuentras algún problema o tienes preguntas, por favor abre un issue en el repositorio.

---

**Desarrollado con ❤️ siguiendo mejores prácticas de Python**
