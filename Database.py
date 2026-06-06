# database.py

import mysql.connector
from Config import DB_CONFIG

def get_connection():
    return mysql.connector.connect(**DB_CONFIG)

def setup():
    #  Create database
    con = mysql.connector.connect(
        host="localhost",
        user=DB_CONFIG["user"],
        password=DB_CONFIG["password"]
    )
    cur = con.cursor()
    cur.execute("CREATE DATABASE IF NOT EXISTS air_tracker")
    con.commit()
    con.close()

    #  Create tables
    con = get_connection()
    cur = con.cursor()

    cur.execute("""
        CREATE TABLE IF NOT EXISTS airport (
            airport_id   INT AUTO_INCREMENT PRIMARY KEY,
            iata_code    VARCHAR(10) UNIQUE,
            icao_code    VARCHAR(10),
            name         VARCHAR(200),
            city         VARCHAR(100),
            country      VARCHAR(100),
            latitude     FLOAT,
            longitude    FLOAT,
            timezone     VARCHAR(100)
        )
    """)

    cur.execute("""
        CREATE TABLE IF NOT EXISTS aircraft (
            aircraft_id  INT AUTO_INCREMENT PRIMARY KEY,
            registration VARCHAR(20) UNIQUE,
            model        VARCHAR(100),
            manufacturer VARCHAR(100),
            icao_type    VARCHAR(20),
            owner        VARCHAR(100)
        )
    """)

    cur.execute("""
        CREATE TABLE IF NOT EXISTS flights (
            flight_id       VARCHAR(100) PRIMARY KEY,
            flight_number   VARCHAR(20),
            aircraft_reg    VARCHAR(20),
            origin          VARCHAR(10),
            destination     VARCHAR(10),
            sched_departure VARCHAR(30),
            actual_departure VARCHAR(30),
            sched_arrival   VARCHAR(30),
            actual_arrival  VARCHAR(30),
            status          VARCHAR(30),
            airline_name    VARCHAR(100),
            airline_code    VARCHAR(10)
        )
    """)

    cur.execute("""
        CREATE TABLE IF NOT EXISTS airport_delays (
            delay_id        INT AUTO_INCREMENT PRIMARY KEY,
            airport_iata    VARCHAR(10),
            delay_date      VARCHAR(20),
            total_flights   INT,
            delayed_flights INT,
            avg_delay_min   INT,
            canceled_flights INT
        )
    """)

    con.commit()
    con.close()
    print(" Database and tables created!")

if __name__ == "__main__":
    setup()