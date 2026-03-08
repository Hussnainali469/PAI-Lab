"""
Weather App - Flask Backend
Using OpenWeatherMap Free API

To get your free API key:
1. Go to https://openweathermap.org/api
2. Sign up for a free account
3. Get your API key from the dashboard
4. Replace 'YOUR_API_KEY' in config.py with your actual key
"""

from flask import Flask, jsonify, request
import requests
from config import API_KEY, BASE_URL

app = Flask(__name__)


@app.route('/')
def home():
    """Home route with API documentation."""
    return jsonify({
        "message": "Welcome to Weather App API",
        "endpoints": {
            "/weather/<city>": "Get current weather for a city",
            "/weather/coords": "Get weather by coordinates (lat, lon parameters)",
            "/forecast/<city>": "Get 5-day forecast for a city",
            "/health": "Check API health status"
        },
        "example": "/weather/London"
    })


@app.route('/health')
def health_check():
    """Health check endpoint."""
    return jsonify({
        "status": "healthy",
        "service": "Weather App API"
    })


@app.route('/weather/<city>')
def get_weather_by_city(city):
    """
    Get current weather data for a specific city.
    
    Args:
        city: Name of the city
        
    Returns:
        JSON with weather data or error message
    """
    try:
        # Build API URL
        url = f"{BASE_URL}/weather"
        params = {
            "q": city,
            "appid": API_KEY,
            "units": "metric"  # Use Celsius
        }
        
        # Make API request
        response = requests.get(url, params=params)
        data = response.json()
        
        # Check if city was found
        if response.status_code != 200:
            return jsonify({
                "error": True,
                "message": data.get("message", "City not found"),
                "status_code": response.status_code
            }), response.status_code
        
        # Parse and return weather data
        weather_data = {
            "success": True,
            "city": data["name"],
            "country": data["sys"]["country"],
            "coordinates": {
                "latitude": data["coord"]["lat"],
                "longitude": data["coord"]["lon"]
            },
            "weather": {
                "main": data["weather"][0]["main"],
                "description": data["weather"][0]["description"],
                "icon": data["weather"][0]["icon"]
            },
            "temperature": {
                "current": data["main"]["temp"],
                "feels_like": data["main"]["feels_like"],
                "min": data["main"]["temp_min"],
                "max": data["main"]["temp_max"],
                "unit": "Celsius"
            },
            "humidity": data["main"]["humidity"],
            "pressure": data["main"]["pressure"],
            "wind": {
                "speed": data["wind"]["speed"],
                "unit": "m/s"
            },
            "visibility": data.get("visibility", "N/A"),
            "clouds": data["clouds"]["all"]
        }
        
        return jsonify(weather_data)
    
    except requests.exceptions.RequestException as e:
        return jsonify({
            "error": True,
            "message": f"API request failed: {str(e)}"
        }), 500
    except Exception as e:
        return jsonify({
            "error": True,
            "message": f"An error occurred: {str(e)}"
        }), 500


@app.route('/weather/coords')
def get_weather_by_coords():
    """
    Get current weather data by geographic coordinates.
    
    Query Parameters:
        lat: Latitude
        lon: Longitude
        
    Returns:
        JSON with weather data or error message
    """
    lat = request.args.get('lat')
    lon = request.args.get('lon')
    
    if not lat or not lon:
        return jsonify({
            "error": True,
            "message": "Both 'lat' and 'lon' parameters are required"
        }), 400
    
    try:
        url = f"{BASE_URL}/weather"
        params = {
            "lat": lat,
            "lon": lon,
            "appid": API_KEY,
            "units": "metric"
        }
        
        response = requests.get(url, params=params)
        data = response.json()
        
        if response.status_code != 200:
            return jsonify({
                "error": True,
                "message": data.get("message", "Location not found"),
                "status_code": response.status_code
            }), response.status_code
        
        weather_data = {
            "success": True,
            "city": data.get("name", "Unknown"),
            "country": data["sys"]["country"],
            "coordinates": {
                "latitude": data["coord"]["lat"],
                "longitude": data["coord"]["lon"]
            },
            "weather": {
                "main": data["weather"][0]["main"],
                "description": data["weather"][0]["description"],
                "icon": data["weather"][0]["icon"]
            },
            "temperature": {
                "current": data["main"]["temp"],
                "feels_like": data["main"]["feels_like"],
                "min": data["main"]["temp_min"],
                "max": data["main"]["temp_max"],
                "unit": "Celsius"
            },
            "humidity": data["main"]["humidity"],
            "pressure": data["main"]["pressure"],
            "wind": {
                "speed": data["wind"]["speed"],
                "unit": "m/s"
            }
        }
        
        return jsonify(weather_data)
    
    except Exception as e:
        return jsonify({
            "error": True,
            "message": f"An error occurred: {str(e)}"
        }), 500


@app.route('/forecast/<city>')
def get_forecast(city):
    """
    Get 5-day weather forecast for a city (3-hour intervals).
    
    Args:
        city: Name of the city
        
    Returns:
        JSON with forecast data or error message
    """
    try:
        url = f"{BASE_URL}/forecast"
        params = {
            "q": city,
            "appid": API_KEY,
            "units": "metric"
        }
        
        response = requests.get(url, params=params)
        data = response.json()
        
        if response.status_code != 200:
            return jsonify({
                "error": True,
                "message": data.get("message", "City not found"),
                "status_code": response.status_code
            }), response.status_code
        
        # Parse forecast data
        forecasts = []
        for item in data["list"]:
            forecasts.append({
                "datetime": item["dt_txt"],
                "temperature": {
                    "current": item["main"]["temp"],
                    "feels_like": item["main"]["feels_like"],
                    "min": item["main"]["temp_min"],
                    "max": item["main"]["temp_max"]
                },
                "weather": {
                    "main": item["weather"][0]["main"],
                    "description": item["weather"][0]["description"],
                    "icon": item["weather"][0]["icon"]
                },
                "humidity": item["main"]["humidity"],
                "wind_speed": item["wind"]["speed"],
                "clouds": item["clouds"]["all"]
            })
        
        forecast_data = {
            "success": True,
            "city": data["city"]["name"],
            "country": data["city"]["country"],
            "coordinates": {
                "latitude": data["city"]["coord"]["lat"],
                "longitude": data["city"]["coord"]["lon"]
            },
            "forecast_count": len(forecasts),
            "forecasts": forecasts
        }
        
        return jsonify(forecast_data)
    
    except Exception as e:
        return jsonify({
            "error": True,
            "message": f"An error occurred: {str(e)}"
        }), 500


@app.route('/weather/multiple')
def get_multiple_cities():
    """
    Get weather for multiple cities at once.
    
    Query Parameters:
        cities: Comma-separated list of city names
        
    Returns:
        JSON with weather data for all cities
    """
    cities_param = request.args.get('cities')
    
    if not cities_param:
        return jsonify({
            "error": True,
            "message": "'cities' parameter is required (comma-separated)"
        }), 400
    
    cities = [city.strip() for city in cities_param.split(',')]
    results = []
    
    for city in cities[:5]:  # Limit to 5 cities to avoid rate limiting
        try:
            url = f"{BASE_URL}/weather"
            params = {
                "q": city,
                "appid": API_KEY,
                "units": "metric"
            }
            
            response = requests.get(url, params=params)
            data = response.json()
            
            if response.status_code == 200:
                results.append({
                    "city": data["name"],
                    "country": data["sys"]["country"],
                    "temperature": data["main"]["temp"],
                    "weather": data["weather"][0]["main"],
                    "description": data["weather"][0]["description"],
                    "humidity": data["main"]["humidity"]
                })
            else:
                results.append({
                    "city": city,
                    "error": data.get("message", "Not found")
                })
        except Exception as e:
            results.append({
                "city": city,
                "error": str(e)
            })
    
    return jsonify({
        "success": True,
        "count": len(results),
        "weather_data": results
    })


if __name__ == '__main__':
    print("=" * 50)
    print("Weather App - Flask Backend")
    print("=" * 50)
    print("\nAvailable Endpoints:")
    print("  GET /                    - API documentation")
    print("  GET /health              - Health check")
    print("  GET /weather/<city>      - Current weather for city")
    print("  GET /weather/coords      - Weather by coordinates")
    print("  GET /forecast/<city>     - 5-day forecast")
    print("  GET /weather/multiple    - Multiple cities weather")
    print("\n" + "=" * 50)
    
    app.run(debug=True, port=5000)
