import requests

url = "http://127.0.0.1:8000/scrape/bandainamco"

try:
    response = requests.post(url)
    response.raise_for_status()  # Raise an HTTPError for bad responses (4xx or 5xx)
    print("Response:", response.json())
except requests.exceptions.RequestException as e:
    print(f"Error during request: {e}")
