import os
import httpx
from dotenv import load_dotenv

# Load .env file
load_dotenv()

# Fetch credentials
DB_CLIENT_ID = os.getenv("DB_CLIENT_ID")
DB_API_KEY = os.getenv("DB_API_KEY")

# Endpoint to test
BASE_URL = "https://apis.deutschebahn.com/db-api-marketplace/apis/fahrplan/v1/location"
test_station = "Berlin"

# Set headers
headers = {
    "Accept": "application/json",
    "DB-Client-Id": DB_CLIENT_ID,
    "DB-Api-Key": DB_API_KEY
}


def test_credentials():
    url = f"{BASE_URL}/{test_station}"
    try:
        response = httpx.get(url, headers=headers)

        print(f"🔍 Status Code: {response.status_code}")
        if response.status_code == 200:
            stations = response.json()
            print("✅ API key is valid. Sample stations:")
            for station in stations[:5]:
                print(f"   - {station.get('name')} ({station.get('id')})")
        else:
            print("❌ API key or client ID might be invalid.")
            print("Response:", response.text)

    except Exception as e:
        print("❌ Error connecting to Deutsche Bahn API:", e)


if __name__ == "__main__":
    test_credentials()
