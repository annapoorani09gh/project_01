import streamlit as st
import pandas as pd
import pymysql


def create_connection():
    try:
        connection = pymysql.connect(
            host='localhost',
            user='root',
            password='poorani09',
            database='securecheck',
            cursorclass=pymysql.cursors.DictCursor
        )
        return connection
    except Exception as e:
        st.error(f"Database Connection Error: {e}")
        return None

def fetch_data(query):
    connection = create_connection()
    if connection:
        try:
            with connection.cursor() as cursor:
                cursor.execute(query)
                result = cursor.fetchall()
                df = pd.DataFrame(result)
                return df
        finally:
            connection.close()
    else:
        return pd.DataFrame()

st.set_page_config(page_title="Police Securecheck Dashboard", layout="wide")

st.title("Securecheck: Police Check post Digital Ledger")
st.markdown("Real-Time monitoring and insights for law enforcement")

query = "SELECT * FROM police_logs"
data = fetch_data(query)
st.dataframe(data, use_container_width=True)

st.header("Key Metrics")

column1, column2,column3,column4 = st.columns(4)  
with column1:
    total_stops = data.shape[0]
    st.metric("Total Police Stops", total_stops)
with column2:
    arrests = data[data['stop_outcome'].str.contains("arrest", case=False, na=False)].shape[0]
    st.metric("Total Arrests", arrests)
with column3:
    warnings = data[data['stop_outcome'].str.contains("warning", case=False, na=False)].shape[0]
    st.metric("Total Warnings", warnings)
with column4:
    drugs_related = data[data['drugs_related_stop'] == 1].shape[0]
    st.metric("Total Drugs Related Stops", drugs_related)


st.header("Advanced Insights")

selected_query=st.selectbox("Select to Run a Query", [
    "Total Stops of Drug Related",
    "Frequently Searched Vehicles",
    "Highest Arrests Rate of Driver Age",
    "Gender of Drivers Stopped in each Country",
    "Maximum Search Rate Combo of Race & Gender",
    "Most Traffic Stops at the Time of Day",
    "Average Stops at different violation",
    "Most liked lead to Arrests at Night Stops",
    "Most Search or Arrests on Violation",
    "Most Common Young Drivers on Violation",
    "Rare Arrests or Serach on Violation",
    "Highest Rate of Drug-Related Stops at Countries",
    "Arrest Rate by Country & Violation",
    "Most Stops with Search Conducted at Countries",
    "Total Breakdown of Stops and Arrests",
    "Driver Violation Based on Age and Race",
    "Number of Stops by Year, Mon, Hr of the Day",
    "Violation of High Search and Arrest Rate",
    "Violation of Highest Arrest Rates",
    "Driver Demographics by Country"
])

query_map = {
    "Total Stops of Drug Related": "SELECT COUNT(*) AS total_stops FROM police_logs",
    "Frequently Searched Vehicles": "SELECT search_type, COUNT(*) AS count FROM police_logs GROUP BY search_type ORDER BY count DESC LIMIT 10",
    "Highest Arrests Rate of Driver Age": "SELECT CASE WHEN driver_age<25 THEN '<25' WHEN driver_age BETWEEN 25 AND 40 THEN '25-40' WHEN driver_age BETWEEN 41 AND 60 THEN '41-60' ELSE '60+' END AS age_group, ROUND(SUM(CASE WHEN is_arrested=1 THEN 1 ELSE 0 END)100.0/COUNT(),2) AS arrest_rate FROM police_logs GROUP BY age_group ORDER BY arrest_rate DESC LIMIT 1",
    "Gender of Drivers Stopped in each Country" : "SELECT country_name, driver_gender, COUNT(*) AS total_stops FROM police_logs GROUP BY country_name, driver_gender ORDER BY country_name",
    "Maximum Search Rate Combo of Race & Gender" : "SELECT driver_race, driver_gender, ROUND(SUM(CASE WHEN search_conducted='Yes' THEN 1 ELSE 0 END)100.0/COUNT(),2) AS search_rate FROM police_logs GROUP BY driver_race, driver_gender ORDER BY search_rate DESC LIMIT 1",
    "Most Traffic Stops at the Time of Day" : "SELECT HOUR(stop_time) AS hour, COUNT(*) AS total_stops FROM police_logs GROUP BY hour ORDER BY total_stops DESC LIMIT 1",
    "Average Stops at different violation" : "SELECT violation, ROUND(AVG(CAST(stop_duration AS DECIMAL(10,2))),2) AS avg_duration FROM police_logs GROUP BY violation ORDER BY avg_duration DESC",
    "Most liked lead to Arrests at Night Stops" : "SELECT CASE WHEN HOUR(stop_time) BETWEEN 20 AND 23 OR HOUR(stop_time) BETWEEN 0 AND 5 THEN 'Night' ELSE 'Day' END AS time_period, ROUND(SUM(CASE WHEN is_arrested=1 THEN 1 ELSE 0 END)100.0/COUNT(),2) AS arrest_rate FROM police_logs GROUP BY time_period",
    "Most Search or Arrests on Violation" : "SELECT violation, SUM(CASE WHEN search_conducted='Yes' THEN 1 ELSE 0 END) AS total_searches, SUM(CASE WHEN is_arrested=1 THEN 1 ELSE 0 END) AS total_arrests FROM police_logs GROUP BY violation ORDER BY total_searches+total_arrests DESC LIMIT 5",
    "Most Common Young Drivers on Violation" : "SELECT violation, COUNT(*) AS total_cases FROM police_logs WHERE driver_age<25 GROUP BY violation ORDER BY total_cases DESC LIMIT 5",
    "Rare Arrests or Serach on Violation" : "SELECT violation, ROUND(SUM(CASE WHEN search_conducted='Yes' THEN 1 ELSE 0 END)100.0/COUNT(),2) AS search_rate, ROUND(SUM(CASE WHEN is_arrested=1 THEN 1 ELSE 0 END)100.0/COUNT(),2) AS arrest_rate FROM police_logs GROUP BY violation HAVING search_rate<1 AND arrest_rate<1",
    "Highest Rate of Drug-Related Stops at Countries" : "SELECT country_name, ROUND(SUM(CASE WHEN drugs_related_stop=1 THEN 1 ELSE 0 END)100.0/COUNT(),2) AS drug_stop_rate FROM police_logs GROUP BY country_name ORDER BY drug_stop_rate DESC LIMIT 5",
    "Arrest Rate by Country & Violation" : "SELECT country_name, violation, ROUND(SUM(CASE WHEN is_arrested=1 THEN 1 ELSE 0 END)100.0/COUNT(),2) AS arrest_rate FROM police_logs GROUP BY country_name, violation ORDER BY arrest_rate DESC",
    "Most Stops with Search Conducted at Countries" : "SELECT country_name, COUNT(*) AS total_searches FROM police_logs WHERE search_conducted='Yes' GROUP BY country_name ORDER BY total_searches DESC LIMIT 1",
    "Total Breakdown of Stops and Arrests" : "SELECT YEAR(stop_date) AS year, country_name, ROUND(SUM(CASE WHEN is_arrested=1 THEN 1 ELSE 0 END)100.0/COUNT(),2) AS arrest_rate FROM police_logs GROUP BY year, country_name ORDER BY year, country_name",
    "Driver Violation Based on Age and Race" : "SELECT driver_race, CASE WHEN driver_age<25 THEN '<25' WHEN driver_age BETWEEN 25 AND 40 THEN '25-40' WHEN driver_age BETWEEN 41 AND 60 THEN '41-60' ELSE '60+' END AS age_group, violation, COUNT(*) AS total_cases FROM police_logs GROUP BY driver_race, age_group, violation ORDER BY total_cases DESC",
    "Number of Stops by Year, Mon, Hr of the Day" : "SELECT YEAR(stop_date) AS year, MONTH(stop_date) AS month, HOUR(stop_time) AS hour, COUNT(*) AS total_stops FROM police_logs GROUP BY year, month, hour ORDER BY year, month, hour",
    "Violation of High Search and Arrest Rate" : "SELECT violation, ROUND(SUM(CASE WHEN search_conducted='Yes' THEN 1 ELSE 0 END)100.0/COUNT(),2) AS search_rate, ROUND(SUM(CASE WHEN is_arrested=1 THEN 1 ELSE 0 END)100.0/COUNT(),2) AS arrest_rate FROM police_logs GROUP BY violation ORDER BY arrest_rate DESC, search_rate DESC",
    "Violation of Highest Arrest Rates" : "SELECT country_name, ROUND(AVG(driver_age),1) AS avg_age, COUNT(DISTINCT driver_gender) AS gender_variety, COUNT(DISTINCT driver_race) AS race_variety FROM police_logs GROUP BY country_name",
    "Driver Demographics by Country" : "SELECT violation, ROUND(SUM(CASE WHEN is_arrested=1 THEN 1 ELSE 0 END)100.0/COUNT(),2) AS arrest_rate FROM police_logs GROUP BY violation ORDER BY arrest_rate DESC LIMIT 5",

}

# ---------- Run Selected Query ----------
if st.button("Run Query"):
    result = fetch_data(query_map[selected_query])
    if not result.empty:
       st.dataframe(result, width="content")

    else:
        st.warning("No data found for this query.")

st.markdown("*")

# ---------- Add New Log & Predict ----------
st.header("📕 Add New Police Log & Predict Outcome & Violation")

with st.form("New log form 😇"):
    stop_date = st.date_input("Stop Date")
    stop_time = st.time_input("Stop Time")
    country_name = st.text_input("Country Name")
    driver_gender = st.selectbox("Driver Gender", ["Male", "Female"])
    driver_age = st.number_input("Driver Age", min_value=18, max_value=100, value=25)
    driver_race = st.text_input("Driver Race")
    search_conducted = st.selectbox("Search Conducted", ["0", "1"])
    search_type = st.text_input("Search Type")
    stop_duration = st.selectbox("Stop Duration", ["0", "1"])
    drugs_related_stop = st.selectbox("Was it drug related?", ["Yes", "No"])
    vehicle_number = st.text_input("Vehicle Number")

    submitted = st.form_submit_button("Predict Stop Outcome & Violation")


if submitted:
    from datetime import datetime

    search_conducted_val = int(search_conducted)
    stop_duration_val = int(stop_duration)
    drugs_related_stop_val = 1 if drugs_related_stop == "Yes" else 0

    # Combine date and time
    stop_datetime = datetime.combine(stop_date, stop_time)

    # Filter data
    filtered_data = data[
        (data["driver_gender"] == driver_gender) &
        (data["driver_age"] == driver_age) &
        (data["stop_duration"] == stop_duration_val) &
        (data["search_conducted"] == search_conducted_val) &
        (data["drugs_related_stop"] == drugs_related_stop_val)
    ]

    # Predict
    if not filtered_data.empty:
        predicted_outcome = filtered_data["stop_outcome"].mode()[0]
        predicted_violation = filtered_data["violation_outcome"].mode()[0]
    else:
        predicted_outcome = "Warning"
        predicted_violation = "Speeding"

    search_text = "A search was conducted" if search_conducted_val else "No search was conducted"
    drug_text = "Was drug related" if drugs_related_stop_val else "Was not found"

    st.markdown(f"""
    *Prediction Summary*
    - Predicted Violation: *{predicted_violation}*
    - Predicted Stop Outcome: *{predicted_outcome}*

    🧚🏻 A {driver_age}-year-old {driver_gender} driver in {country_name} 
    was stopped at {stop_datetime.strftime('%I:%M %p on %Y-%m-%d')}.  
    {search_text}, and the stop {drug_text}.  
    Stop Duration: *{stop_duration_val}*, Vehicle Number: **{vehicle_number}*
    """)



        