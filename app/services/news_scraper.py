import requests
import os

# Base URL for NewsData.io API
BASE_URL = "https://newsdata.io/api/1/news"

def fetch_economy_news(api_key: str, language: str = "en", category: str = "business", page: str = None, size: int = 5) -> dict:
    """
    Fetches economy news articles from NewsData.io API.

    Args:
        api_key (str): Your NewsData.io API key.
        language (str): The language of the news articles (default: "en").
        category (str): The category of the news articles (default: "business").
        page (str, optional): The next page ID for pagination. Defaults to None.
        size (int, optional): The number of results to return per page (default: 5).

    Returns:
        dict: A dictionary containing the API response, or an error message.
    """
    params = {
        "apikey": api_key,
        "language": language,
        "category": category,
        "size": size, # Added size parameter
    }
    if page:
        params["page"] = page

    try:
        response = requests.get(BASE_URL, params=params, timeout=10)
        response.raise_for_status()  # Raise an exception for HTTP errors
        return response.json()
    except requests.exceptions.HTTPError as http_err:
        print(f"HTTP error occurred: {http_err}")
        print(f"Response content: {response.text}")
        return {"error": f"HTTP error: {http_err}", "details": response.text}
    except requests.exceptions.ConnectionError as conn_err:
        print(f"Connection error occurred: {conn_err}")
        return {"error": f"Connection error: {conn_err}"}
    except requests.exceptions.Timeout as timeout_err:
        print(f"Timeout error occurred: {timeout_err}")
        return {"error": f"Request timed out: {timeout_err}"}
    except requests.exceptions.RequestException as req_err:
        print(f"An unexpected error occurred: {req_err}")
        return {"error": f"An unexpected error occurred: {req_err}"}

if __name__ == "__main__":
    # This block is for testing the function independently.
    # In a real application, you'd get the API key more securely,
    # e.g., from environment variables.
    NEWS_API_KEY = os.getenv("NEWSDATA_API_KEY")

    if not NEWS_API_KEY:
        print("Please set the NEWSDATA_API_KEY environment variable for testing.")
    else:
        print("Fetching business news (English)...")
        # Added size parameter to the test call
        news_data = fetch_economy_news(NEWS_API_KEY, category="business", size=5)

        if "error" in news_data:
            print(f"Error fetching news: {news_data['error']}")
            if "details" in news_data:
                print(f"Details: {news_data['details']}")
        elif news_data and "results" in news_data:
            print(f"Successfully fetched {len(news_data['results'])} articles.")
            for i, article in enumerate(news_data["results"][:3]): # Print first 3 articles
                print(f"\n--- Article {i+1} ---")
                print(f"Title: {article.get('title')}")
                print(f"Link: {article.get('link')}")
                print(f"Snippet: {article.get('description')}") # Use description as a snippet
                print(f"Content: {article.get('content')}") # Full content is important for LLM app
        else:
            print("No news found or unexpected response format.")
            print(news_data)