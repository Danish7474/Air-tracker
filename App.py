# app.py

import streamlit as st
import pandas as pd
import plotly.express as px
from Database import get_connection
from Queries import q1, q2, q3, q4, q5, q6, q7, q8, q9, q10, q11

st.set_page_config(page_title="✈️ Air Tracker", layout="wide")
st.title(" Air Tracker: Flight Analytics")

# Sidebar menu
page = st.sidebar.radio("Go to", [
    " Home",
    " Search Flights",
    " Airport Info",
    " Delays",
    " Leaderboard",
    " SQL Queries"
])

def db_read(sql):
    con = get_connection()
    df = pd.read_sql(sql, con)
    con.close()
    return df

# ── HOME ──────────────────────────────────────────────────────
if page == " Home":
    c1, c2, c3 = st.columns(3)
    c1.metric(" Airports",  db_read("SELECT COUNT(*) AS n FROM airport")["n"][0])
    c2.metric(" Flights",   db_read("SELECT COUNT(*) AS n FROM flights")["n"][0])
    c3.metric(" Aircraft",  db_read("SELECT COUNT(*) AS n FROM aircraft")["n"][0])

    st.subheader("Flights by Status")
    df = db_read("SELECT status, COUNT(*) AS count FROM flights GROUP BY status")
    if not df.empty:
        st.plotly_chart(px.pie(df, names="status", values="count"), use_container_width=True)

    st.subheader("Top Airlines")
    df2 = db_read("""
        SELECT airline_name, COUNT(*) AS flights FROM flights
        WHERE airline_name IS NOT NULL
        GROUP BY airline_name ORDER BY flights DESC LIMIT 10
    """)
    if not df2.empty:
        st.plotly_chart(px.bar(df2, x="airline_name", y="flights"), use_container_width=True)

# ── SEARCH FLIGHTS ────────────────────────────────────────────
elif page == " Search Flights":
    st.subheader("Search Flights")

    col1, col2 = st.columns(2)
    flight_no = col1.text_input("Flight Number")
    status    = col2.selectbox("Status", ["All", "Arrived", "Delayed", "Cancelled", "EnRoute"])

    sql = "SELECT * FROM flights WHERE 1=1"
    if flight_no:
        sql += f" AND flight_number LIKE '%{flight_no}%'"
    if status != "All":
        sql += f" AND status = '{status}'"
    sql += " LIMIT 100"

    st.dataframe(db_read(sql), use_container_width=True)

# ── AIRPORT INFO ──────────────────────────────────────────────
elif page == " Airport Info":
    st.subheader("Airport Details")
    airports = db_read("SELECT iata_code, name FROM airport")
    pick = st.selectbox("Select Airport", airports["iata_code"].tolist())

    row = db_read(f"SELECT * FROM airport WHERE iata_code = '{pick}'").iloc[0]
    st.write(f"**Name:** {row['name']}")
    st.write(f"**City:** {row['city']}  |  **Country:** {row['country']}")
    st.write(f"**Timezone:** {row['timezone']}")
    st.map(pd.DataFrame({"lat": [row["latitude"]], "lon": [row["longitude"]]}))

    st.subheader("Flights at this Airport")
    st.dataframe(db_read(f"""
        SELECT flight_number, origin, destination, status, sched_departure
        FROM flights WHERE origin='{pick}' OR destination='{pick}' LIMIT 20
    """), use_container_width=True)

# ── DELAYS ────────────────────────────────────────────────────
elif page == " Delays":
    st.subheader("Delay Analysis")
    df = db_read("SELECT * FROM airport_delays")
    if df.empty:
        st.warning("No delay data yet.")
    else:
        st.plotly_chart(
            px.bar(df, x="airport_iata", y="avg_delay_min", title="Avg Delay by Airport",
                   color="avg_delay_min", color_continuous_scale="Reds"),
            use_container_width=True
        )
        st.dataframe(df, use_container_width=True)

# ── LEADERBOARD ───────────────────────────────────────────────
elif page == " Leaderboard":
    st.subheader("Busiest Routes")
    st.dataframe(db_read("""
        SELECT origin, destination, COUNT(*) AS flights
        FROM flights GROUP BY origin, destination
        ORDER BY flights DESC LIMIT 10
    """), use_container_width=True)

    st.subheader("Top 3 Destination Airports")
    st.dataframe(q4(), use_container_width=True)

# ── SQL QUERIES ───────────────────────────────────────────────
elif page == " SQL Queries":
    st.subheader("Run SQL Queries")
    choice = st.selectbox("Pick a Query", [
        "Q1 - Flights per model", "Q2 - Aircraft >5 flights",
        "Q3 - Airports >5 outbound", "Q4 - Top 3 destinations",
        "Q5 - Domestic/International", "Q6 - Recent DEL arrivals",
        "Q7 - No arrival airports", "Q8 - Status per airline",
        "Q9 - Cancelled flights", "Q10 - City pairs", "Q11 - Delay %"
    ])
    qmap = {
        "Q1 - Flights per model": q1, "Q2 - Aircraft >5 flights": q2,
        "Q3 - Airports >5 outbound": q3, "Q4 - Top 3 destinations": q4,
        "Q5 - Domestic/International": q5, "Q6 - Recent DEL arrivals": q6,
        "Q7 - No arrival airports": q7, "Q8 - Status per airline": q8,
        "Q9 - Cancelled flights": q9, "Q10 - City pairs": q10, "Q11 - Delay %": q11
    }
    if st.button(" Run"):
        df = qmap[choice]()
        st.success(f"{len(df)} rows")
        st.dataframe(df, use_container_width=True)