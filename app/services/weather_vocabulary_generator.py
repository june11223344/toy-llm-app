from typing import List, Dict

def generate_weather_vocabulary(weather_description: str) -> List[Dict[str, str]]:
    """
    Generates a list of vocabulary and expressions related to a given weather description.
    This is a rule-based approach for the initial iteration.

    Args:
        weather_description (str): The weather description from the weather API (e.g., "clear sky", "light rain").

    Returns:
        List[Dict[str, str]]: A list of dictionaries, each containing 'word' and 'description'.
    """
    weather_description_lower = weather_description.lower()
    vocabulary_list = []

    # Rule-based vocabulary generation
    if "clear" in weather_description_lower or "sun" in weather_description_lower:
        vocabulary_list.extend([
            {"word": "sunny", "description": "Bright with sunshine."},
            {"word": "clear sky", "description": "A sky with no clouds."},
            {"word": "bright", "description": "Giving out or reflecting much light; shining."},
            {"word": "sunbeam", "description": "A ray of sunlight."},
            {"word": "glorious", "description": "Having a striking beauty or splendor."}
        ])
    if "cloud" in weather_description_lower or "overcast" in weather_description_lower:
        vocabulary_list.extend([
            {"word": "cloudy", "description": "Full of or covered with clouds."},
            {"word": "overcast", "description": "Covered with clouds; dull."},
            {"word": "gloomy", "description": "Dark or dim; causing a feeling of sadness."},
            {"word": "dull", "description": "Lacking brightness, vividness, or sheen."},
            {"word": "grey sky", "description": "A sky full of grey clouds."}
        ])
    if "rain" in weather_description_lower or "drizzle" in weather_description_lower or "shower" in weather_description_lower:
        vocabulary_list.extend([
            {"word": "rainy", "description": "Having a lot of rain."},
            {"word": "drizzle", "description": "Light rain falling in very fine drops."},
            {"word": "shower", "description": "A brief fall of rain."},
            {"word": "downpour", "description": "A heavy fall of rain."},
            {"word": "umbrella", "description": "A device for protection against rain."},
            {"word": "puddle", "description": "A small pool of liquid, especially of rainwater on a street or road."},
            {"word": "raindrop", "description": "A single drop of rain."}
        ])
    if "storm" in weather_description_lower or "thunder" in weather_description_lower or "lightning" in weather_description_lower:
        vocabulary_list.extend([
            {"word": "stormy", "description": "Affected by a storm."},
            {"word": "thunder", "description": "A loud rumbling or crashing noise heard after a lightning flash."},
            {"word": "lightning", "description": "A natural electrical discharge of very short duration in the atmosphere."},
            {"word": "gale", "description": "A very strong wind."},
            {"word": "tempest", "description": "A violent windy storm."}
        ])
    if "snow" in weather_description_lower or "sleet" in weather_description_lower:
        vocabulary_list.extend([
            {"word": "snowy", "description": "Characterized by a fall of snow."},
            {"word": "snowflake", "description": "A single crystal of snow."},
            {"word": "sleet", "description": "Rain and snow mixed, or hail and snow."},
            {"word": "blizzard", "description": "A severe snowstorm with high winds and low visibility."},
            {"word": "frost", "description": "A deposit of small white ice crystals formed on the ground or other surfaces when the temperature falls below freezing."}
        ])
    if "wind" in weather_description_lower or "breeze" in weather_description_lower:
        vocabulary_list.extend([
            {"word": "windy", "description": "Marked by or exposed to strong winds."},
            {"word": "breeze", "description": "A gentle wind."},
            {"word": "gust", "description": "A brief, strong rush of wind."}
        ])
    if "fog" in weather_description_lower or "mist" in weather_description_lower:
        vocabulary_list.extend([
            {"word": "foggy", "description": "Full of or accompanied by fog."},
            {"word": "misty", "description": "Full of or characterized by mist."},
            {"word": "haze", "description": "A slight obscuration of the lower atmosphere, typically due to fine particles suspended in the air."}
        ])
    
    # Remove duplicates
    unique_vocabulary = []
    seen_words = set()
    for item in vocabulary_list:
        if item["word"] not in seen_words:
            unique_vocabulary.append(item)
            seen_words.add(item["word"])
            
    return unique_vocabulary

if __name__ == "__main__":
    # Example Usage
    print("Vocabulary for 'clear sky':")
    print(generate_weather_vocabulary("clear sky"))
    print("\nVocabulary for 'light rain':")
    print(generate_weather_vocabulary("light rain"))
    print("\nVocabulary for 'thunderstorm with heavy rain':")
    print(generate_weather_vocabulary("thunderstorm with heavy rain"))
    print("\nVocabulary for 'snowing':")
    print(generate_weather_vocabulary("snowing"))