import requests
from django.conf import settings

def get_fixtures(params=None):
    headers = {
        'x-rapidapi-host': "v3.football.api-sports.io",
        'x-rapidapi-key': settings.API_SPORTS_KEY
    }
    url = f"{settings.API_SPORTS_BASE_URL}fixtures"
    
    # Default parameters if likely needed, but user can pass params
    # For demonstration if no params, maybe show live matches or next matches
    if not params:
        params = {'live': 'all'} 
        
    try:
        response = requests.get(url, headers=headers, params=params)
        response.raise_for_status()
        return response.json()
    except requests.RequestException as e:
        print(f"Error fetching fixtures: {e}")
        return None
