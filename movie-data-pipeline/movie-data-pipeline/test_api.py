# test_api.py
import requests
import os
from dotenv import load_dotenv

load_dotenv()

api_key = os.getenv('OMDB_API_KEY')
print(f"API Key from .env: {api_key}")

if not api_key or api_key == 'your_api_key_here':
    print(" ERROR: Please update your .env file with the actual API key")
else:
    url = "http://www.omdbapi.com/"
    params = {
        'apikey': api_key,
        't': 'Toy Story',
        'type': 'movie'
    }

    try:
        print("Testing API connection...")
        response = requests.get(url, params=params)
        data = response.json()

        print("API Response:")
        if data.get('Response') == 'True':
            print(" API is working!")
            print(f"Movie: {data.get('Title')}")
            print(f"Director: {data.get('Director')}")
            print(f"Year: {data.get('Year')}")
            print(f"IMDb Rating: {data.get('imdbRating')}")
        else:
            print(" API Error:", data.get('Error'))
            
    except Exception as e:
        print(f" Request failed: {e}")