# queries.py

import pandas as pd
from Database import get_connection

def run(sql):
    con = get_connection()
    df = pd.read_sql(sql, con)
    con.close()
    return df

# Q1: Total flights per aircraft model
def q1():
    return run("""
        SELECT ac.model, COUNT(*) AS total_flights
        FROM flights f JOIN aircraft ac ON f.aircraft_reg = ac.registration
        GROUP BY ac.model ORDER BY total_flights DESC
    """)

# Q2: Aircraft with more than 5 flights
def q2():
    return run("""
        SELECT ac.registration, ac.model, COUNT(*) AS flight_count
        FROM flights f JOIN aircraft ac ON f.aircraft_reg = ac.registration
        GROUP BY ac.registration, ac.model
        HAVING flight_count > 5
    """)

# Q3: Airports with more than 5 outbound flights
def q3():
    return run("""
        SELECT a.name, a.iata_code, COUNT(*) AS outbound
        FROM flights f JOIN airport a ON f.origin = a.iata_code
        GROUP BY a.iata_code, a.name
        HAVING outbound > 5 ORDER BY outbound DESC
    """)

# Q4: Top 3 destination airports
def q4():
    return run("""
        SELECT a.name, a.city, COUNT(*) AS arrivals
        FROM flights f JOIN airport a ON f.destination = a.iata_code
        GROUP BY a.iata_code, a.name, a.city
        ORDER BY arrivals DESC LIMIT 3
    """)

# Q5: Domestic or International
def q5():
    return run("""
        SELECT f.flight_number, orig.iata_code AS origin, dest.iata_code AS destination,
               CASE WHEN orig.country = dest.country THEN 'Domestic' ELSE 'International' END AS type
        FROM flights f
        JOIN airport orig ON f.origin = orig.iata_code
        JOIN airport dest ON f.destination = dest.iata_code
    """)

# Q6: 5 recent arrivals at DEL
def q6():
    return run("""
        SELECT f.flight_number, f.aircraft_reg, orig.name AS from_airport, f.actual_arrival
        FROM flights f JOIN airport orig ON f.origin = orig.iata_code
        WHERE f.destination = 'DEL' AND f.actual_arrival IS NOT NULL
        ORDER BY f.actual_arrival DESC LIMIT 5
    """)

# Q7: Airports with no arrivals
def q7():
    return run("""
        SELECT name, iata_code, city FROM airport
        WHERE iata_code NOT IN (SELECT DISTINCT destination FROM flights WHERE destination IS NOT NULL)
    """)

# Q8: Flight count by status per airline
def q8():
    return run("""
        SELECT airline_name,
               SUM(CASE WHEN status='Arrived'   THEN 1 ELSE 0 END) AS on_time,
               SUM(CASE WHEN status='Delayed'   THEN 1 ELSE 0 END) AS delayed,
               SUM(CASE WHEN status='Cancelled' THEN 1 ELSE 0 END) AS cancelled,
               COUNT(*) AS total
        FROM flights WHERE airline_name IS NOT NULL
        GROUP BY airline_name ORDER BY total DESC
    """)

# Q9: All cancelled flights
def q9():
    return run("""
        SELECT f.flight_number, f.aircraft_reg, orig.name AS origin, dest.name AS destination,
               f.sched_departure
        FROM flights f
        JOIN airport orig ON f.origin = orig.iata_code
        JOIN airport dest ON f.destination = dest.iata_code
        WHERE f.status = 'Cancelled'
        ORDER BY f.sched_departure DESC
    """)

# Q10: City pairs with more than 2 aircraft models
def q10():
    return run("""
        SELECT orig.city AS from_city, dest.city AS to_city, COUNT(DISTINCT ac.model) AS models
        FROM flights f
        JOIN airport orig ON f.origin = orig.iata_code
        JOIN airport dest ON f.destination = dest.iata_code
        JOIN aircraft ac  ON f.aircraft_reg = ac.registration
        GROUP BY orig.city, dest.city
        HAVING models > 2
    """)

# Q11: Delay % per destination
def q11():
    return run("""
        SELECT a.name, a.iata_code, COUNT(*) AS total,
               SUM(CASE WHEN f.status='Delayed' THEN 1 ELSE 0 END) AS delayed,
               ROUND(100.0 * SUM(CASE WHEN f.status='Delayed' THEN 1 ELSE 0 END) / COUNT(*), 2) AS delay_pct
        FROM flights f JOIN airport a ON f.destination = a.iata_code
        GROUP BY a.iata_code, a.name
        ORDER BY delay_pct DESC
    """)

if __name__ == "__main__":
    print("Q1:\n", q1())
    print("Q2:\n", q2())
    print("Q3:\n", q3())
    print("Q4:\n", q4())
    print("Q5:\n", q5().head())
    print("Q6:\n", q6())
    print("Q7:\n", q7())
    print("Q8:\n", q8())
    print("Q9:\n", q9())
    print("Q10:\n", q10())
    print("Q11:\n", q11())