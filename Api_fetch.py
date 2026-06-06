# api_fetch.py

import requests
import time
from Config import HEADERS, API_HOST, AIRPORTS
from datetime import datetime, timedelta

# Get airport info 
def get_airport(iata):
    url = f"https://{API_HOST}/airports/iata/{iata}"
    try:
        r = requests.get(url, headers=HEADERS)
        r.raise_for_status()
        print(f" Airport: {iata}")
        return r.json()
    except:
        print(f" Failed: {iata}")
        return None

#  Get flights for an airport 
def get_flights(iata):
    yesterday = (datetime.now() - timedelta(days=1)).strftime("%Y-%m-%d")
    all_flights = []
    time_slots = [
        (f"{yesterday}T00:00", f"{yesterday}T11:59"),
        (f"{yesterday}T12:00", f"{yesterday}T23:59")
    ]
    for from_time, to_time in time_slots:
        url = f"https://{API_HOST}/flights/airports/iata/{iata}/{from_time}/{to_time}"
        try:
            r = requests.get(url, headers=HEADERS, params={
                "direction": "Both",
                "withCancelled": "true"
            })
            r.raise_for_status()
            data = r.json()
            flights = data.get("arrivals", []) + data.get("departures", [])
            all_flights.extend(flights)
            print(f"✅ Flights for {iata} ({from_time}): {len(flights)}")
        except Exception as e:
            print(f"❌ Failed flights {iata}: {e}")
        time.sleep(2)  # ← wait 2 seconds between each request
    return all_flights

# Get aircraft info
def get_aircraft(reg):
    url = f"https://{API_HOST}/aircrafts/reg/{reg}"
    try:
        r = requests.get(url, headers=HEADERS)
        r.raise_for_status()
        return r.json()
    except:
        return None

#Get delay info 
def get_delays(iata):
    url = f"https://{API_HOST}/airports/iata/{iata}/stats/delays"
    try:
        r = requests.get(url, headers=HEADERS)
        r.raise_for_status()
        return r.json()
    except:
        return None