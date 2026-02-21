import requests
import os
from typing import Dict, Any, Optional

OPENWEATHERMAP_API_URL = "http://api.openweathermap.org/data/2.5/weather"

def get_current_weather(city: str, api_key: str) -> Optional[Dict[str, Any]]:
    """
    Fetches current weather data for a given city from OpenWeatherMap API.

    Args:
        city (str): The name of the city.
        api_key (str): Your OpenWeatherMap API key.

    Returns:
        Optional[Dict[str, Any]]: A dictionary containing weather data (main, description, temp, feels_like, etc.),
                                   or None if the request fails or city is not found.
    """
    params = {
        "q": city,
        "appid": api_key,
        "units": "metric",  # Get temperature in Celsius
        "lang": "en"        # Get weather description in English
    }

    try:
        response = requests.get(OPENWEATHERMAP_API_URL, params=params)
        response.raise_for_status()  # Raise an HTTPError for bad responses (4xx or 5xx)
        data = response.json()

        # Extract relevant information
        weather_info = {
            "city": data.get("name"),
            "temperature": data.get("main", {}).get("temp"),
            "feels_like": data.get("main", {}).get("feels_like"),
            "description": data.get("weather", [{}])[0].get("description"),
            "main": data.get("weather", [{}])[0].get("main"),
            "humidity": data.get("main", {}).get("humidity"),
            "wind_speed": data.get("wind", {}).get("speed")
        }
        return weather_info

    except requests.exceptions.HTTPError as http_err:
        print(f"HTTP error occurred: {http_err} - Response: {http_err.response.text}")
        if http_err.response.status_code == 401:
            print("Error: Invalid API key. Please check your WEATHER_API_KEY.")
        elif http_err.response.status_code == 404:
            print(f"Error: City '{city}' not found.")
        return None
    except requests.exceptions.ConnectionError as conn_err:
        print(f"Connection error occurred: {conn_err}")
        return None
    except requests.exceptions.Timeout as timeout_err:
        print(f"Timeout error occurred: {timeout_err}")
        return None
    except requests.exceptions.RequestException as req_err:
        print(f"An unexpected error occurred: {req_err}")
        return None
    except Exception as e:
        print(f"An unexpected error occurred during weather data processing: {e}")
        return None

if __name__ == "__main__":
    # Example usage (requires setting WEATHER_API_KEY environment variable)
    # For testing, you can temporarily set it like: os.environ["WEATHER_API_KEY"] = "YOUR_KEY_HERE"
    api_key = os.getenv("WEATHER_API_KEY")
    if not api_key:
        print("Please set the WEATHER_API_KEY environment variable.")
    else:
        # Test with a known city
        weather_data = get_current_weather(city="Seoul", api_key=api_key)
        if weather_data:
            print(f"Weather in {weather_data['city']}:")
            print(f"  Description: {weather_data['description']}")
            print(f"  Temperature: {weather_data['temperature']}°C")
            print(f"  Feels like: {weather_data['feels_like']}°C")
        else:
            print("Failed to retrieve weather data.")
        
        # Test with a non-existent city
        weather_data_invalid = get_current_weather(city="NonExistentCity123", api_key=api_key)
        if not weather_data_invalid:
            print("\nSuccessfully handled non-existent city.")
