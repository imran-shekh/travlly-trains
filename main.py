import os
from fastapi import FastAPI, Request, HTTPException
from fastapi.responses import HTMLResponse, JSONResponse
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates
from dotenv import load_dotenv
from typing import Optional
from datetime import datetime
import httpx

load_dotenv()

app = FastAPI()
app.mount("/static", StaticFiles(directory="static"), name="static")
templates = Jinja2Templates(directory="templates")

DB_CLIENT_ID = os.getenv("DB_CLIENT_ID")
DB_API_KEY = os.getenv("DB_API_KEY")

HEADERS = {
    "Accept": "application/json",
    "DB-Client-Id": DB_CLIENT_ID,
    "DB-Api-Key": DB_API_KEY,
}

BASE_URL = "https://apis.deutschebahn.com/db-api-marketplace/apis/fahrplan/v1"


async def get_station_id(name: str) -> Optional[str]:
    try:
        url = f"{BASE_URL}/location/{name}"
        async with httpx.AsyncClient() as client:
            response = await client.get(url, headers=HEADERS)

        if response.status_code != 200:
            print(
                f"❌ Failed station lookup for {name}: {response.status_code}")
            return None

        stations = response.json()

        # Filter for stations with type 'STATION' (avoid POIs or other place types)
        for station in stations:
            if station.get("type") == "STATION" and "id" in station:
                print(f"✅ Found station ID for {name}: {station['id']}")
                return station["id"]

        print(f"⚠️ No station ID found for: {name}")
        return None

    except Exception as e:
        print(f"❌ Exception in get_station_id: {e}")
        return None

@app.get("/", response_class=HTMLResponse)
async def index(request: Request):
    return templates.TemplateResponse("index.html", {"request": request})


@app.get("/api/search_trains")
async def search_trains(source: str, destination: str, date: Optional[str] = None):
    try:
        source_id = await get_station_id(source)
        dest_id = await get_station_id(destination)

        if not source_id or not dest_id:
            raise HTTPException(
                status_code=404, detail="Invalid station names")

        travel_date = date or datetime.today().strftime("%Y-%m-%d")

        journey_url = f"{BASE_URL}/journey/{source_id}/{dest_id}/{travel_date}/{time}"

        async with httpx.AsyncClient() as client:
            response = await client.get(journey_url, headers=HEADERS)
            if response.status_code != 200:
                raise HTTPException(
                    status_code=500, detail="DB Journey API failed")
            journeys = response.json().get("journeys", [])

        trains = []
        for i, j in enumerate(journeys):
            trains.append({
                "id": f"T{i+1}",
                "name": j.get("trainName", "Train"),
                "number": j.get("trainNumber", "N/A"),
                "departure": j.get("departure", "--"),
                "arrival": j.get("arrival", "--"),
                "source": source,
                "destination": destination,
                "duration": str(j.get("duration", "--"))
            })

        return {"trains": trains}

    except Exception as e:
        print("❌ Exception:", e)
        raise HTTPException(status_code=500, detail=str(e))


@app.post("/api/book_train/{train_id}")
async def book_train(train_id: str):
    return JSONResponse({"success": True, "message": f"Train {train_id} booked successfully!"})
