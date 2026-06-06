# insert_data.py

import time
from datetime import datetime
from Database import get_connection
from Api_fetch import get_airport, get_flights, get_aircraft, get_delays
from Config import AIRPORTS

def save_airports():
    con = get_connection()
    cur = con.cursor()
    for code in AIRPORTS:
        a = get_airport(code)
        if not a:
            continue
        cur.execute("""
            INSERT IGNORE INTO airport
              (iata_code, icao_code, name, city, country, latitude, longitude, timezone)
            VALUES (%s,%s,%s,%s,%s,%s,%s,%s)
        """, (
            a.get("iata"),
            a.get("icao"),
            a.get("fullName"),
            a.get("municipalityName"),
            a.get("country", {}).get("name") if isinstance(a.get("country"), dict) else a.get("country"),
            a.get("location", {}).get("lat"),
            a.get("location", {}).get("lon"),
            a.get("timeZone")
        ))
        time.sleep(0.5)
    con.commit()
    con.close()
    print(" Airports saved!")

def save_flights():
    con = get_connection()
    cur = con.cursor()
    all_regs = set()

    for code in AIRPORTS:
        flights = get_flights(code)
        for f in flights:
            reg = f.get("aircraft", {}).get("reg")
            if reg:
                all_regs.add(reg)

            fid = (f.get("number", "") + "_" +
                   f.get("departure", {}).get("scheduledTime", {}).get("utc", ""))
            cur.execute("""
                INSERT IGNORE INTO flights
                  (flight_id, flight_number, aircraft_reg, origin, destination,
                   sched_departure, actual_departure, sched_arrival, actual_arrival,
                   status, airline_name, airline_code)
                VALUES (%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s)
            """, (
                fid,
                f.get("number"),
                reg,
                f.get("departure", {}).get("airport", {}).get("iata"),
                f.get("arrival",   {}).get("airport", {}).get("iata"),
                f.get("departure", {}).get("scheduledTime", {}).get("local"),
                f.get("departure", {}).get("actualTime",    {}).get("local"),
                f.get("arrival",   {}).get("scheduledTime", {}).get("local"),
                f.get("arrival",   {}).get("actualTime",    {}).get("local"),
                f.get("status"),
                f.get("airline", {}).get("name"),
                f.get("airline", {}).get("iata")
            ))
        time.sleep(0.5)

    con.commit()
    con.close()
    print(" Flights saved!")
    return all_regs

def save_aircraft(regs):
    con = get_connection()
    cur = con.cursor()
    for reg in regs:
        a = get_aircraft(reg)
        if not a:
            continue
        cur.execute("""
            INSERT IGNORE INTO aircraft
              (registration, model, manufacturer, icao_type, owner)
            VALUES (%s,%s,%s,%s,%s)
        """, (
            a.get("reg") or reg,
            a.get("model"),
            a.get("manufacturer"),
            a.get("typecode"),
            a.get("operatorName")
        ))
        time.sleep(0.5)
    con.commit()
    con.close()
    print(" Aircraft saved!")

def save_delays():
    con = get_connection()
    cur = con.cursor()
    today = datetime.now().strftime("%Y-%m-%d")
    for code in AIRPORTS:
        d = get_delays(code)
        if not d:
            continue
        cur.execute("""
            INSERT INTO airport_delays
              (airport_iata, delay_date, total_flights, delayed_flights,
               avg_delay_min, canceled_flights)
            VALUES (%s,%s,%s,%s,%s,%s)
        """, (
            code, today,
            d.get("totalFlights"),
            d.get("delayedFlights"),
            d.get("avgDelay"),
            d.get("cancelledFlights")
        ))
        time.sleep(0.5)
    con.commit()
    con.close()
    print(" Delays saved!")

if __name__ == "__main__":
    print("1️⃣  Saving airports...")
    save_airports()

    print("2️⃣  Saving flights...")
    regs = save_flights()

    print("3️⃣  Saving aircraft...")
    save_aircraft(regs)

    print("4️⃣  Saving delays...")
    save_delays()

    print("\n All done!")
    