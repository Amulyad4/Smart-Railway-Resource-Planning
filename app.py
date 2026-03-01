import streamlit as st
import pandas as pd
import matplotlib.pyplot as plt
import joblib
import numpy as np

st.set_page_config(page_title="Smart Railway Resource Planner", layout="wide")

# Custom Dark Theme Styling
st.markdown("""
<style>
body {
    background-color: #0E1117;
}
.metric-card {
    background: linear-gradient(135deg, #1f4037, #99f2c8);
    padding: 20px;
    border-radius: 15px;
    color: white;
    font-size: 20px;
    text-align: center;
}
.risk-high {
    background-color: #ff4b4b;
    padding: 15px;
    border-radius: 10px;
    color: white;
}
.risk-medium {
    background-color: #ffa500;
    padding: 15px;
    border-radius: 10px;
    color: white;
}
.risk-low {
    background-color: #00c853;
    padding: 15px;
    border-radius: 10px;
    color: white;
}
</style>
""", unsafe_allow_html=True)

st.title("🚆 Smart Railway Resource Planning System")

# Load Data
df = pd.read_csv("railway_data.csv")
df["Date"] = pd.to_datetime(df["Date"])

# =============================
# 🔹 OVERVIEW METRICS
# =============================

st.header("📊 System Overview")

col1, col2, col3 = st.columns(3)

with col1:
    st.metric("Total Routes", df["Route"].nunique())

with col2:
    st.metric("Avg Daily Passengers", int(df["Passenger_Count"].mean()))

with col3:
    peak_route = df.groupby("Route")["Passenger_Count"].sum().idxmax()
    st.metric("Peak Route", peak_route)

# =============================
# 🔹 ROUTE DEMAND ANALYSIS
# =============================

st.header("📈 Demand Analytics")

route = st.selectbox("Select Route", df["Route"].unique())

filtered = df[df["Route"] == route]

daily_demand = filtered.groupby("Date")["Passenger_Count"].sum()

fig, ax = plt.subplots()
ax.plot(daily_demand.index, daily_demand.values)
ax.set_title("Passenger Demand Over Time")
ax.set_xlabel("Date")
ax.set_ylabel("Passengers")
st.pyplot(fig)

# =============================
# 🔹 MONTHLY HEATMAP STYLE
# =============================

st.subheader("📅 Monthly Demand Pattern")

filtered["Month"] = filtered["Date"].dt.month
monthly = filtered.groupby("Month")["Passenger_Count"].mean()

fig2, ax2 = plt.subplots()
ax2.bar(monthly.index, monthly.values)
ax2.set_xlabel("Month")
ax2.set_ylabel("Average Passengers")
st.pyplot(fig2)

# =============================
# 🔹 SMART PREDICTION ENGINE
# =============================

st.header("🔮 Smart Demand Prediction")

model = joblib.load("demand_model.pkl")

input_date = st.date_input("Select Travel Date")
coaches = st.slider("Number of Coaches", 10, 24, 15)

month = input_date.month
day = input_date.day
dayofweek = input_date.weekday()
weekend = 1 if dayofweek >= 5 else 0

prediction = model.predict([[month, day, dayofweek, weekend, coaches]])
predicted_passengers = int(prediction[0])

st.success(f"Predicted Passenger Count: {predicted_passengers}")

# =============================
# 🔹 CONGESTION RISK ANALYSIS
# =============================

st.subheader("🚦 Congestion Risk Level")

seat_capacity = coaches * 72   # assume 72 seats per coach
occupancy_ratio = predicted_passengers / seat_capacity

if occupancy_ratio > 0.9:
    st.error("🔴 High Congestion Risk")
    recommendation = "Add Extra Coaches or Special Train"
elif occupancy_ratio > 0.7:
    st.warning("🟠 Moderate Congestion Risk")
    recommendation = "Consider Adding 1-2 Coaches"
else:
    st.success("🟢 Low Congestion Risk")
    recommendation = "Current Allocation is Sufficient"

st.info(f"📌 Recommendation: {recommendation}")

# =============================
# 🔹 PLATFORM OPTIMIZATION
# =============================

st.header("🛤 Platform Usage Analysis")

platform_usage = filtered["Platform"].value_counts()

fig3, ax3 = plt.subplots()
ax3.bar(platform_usage.index, platform_usage.values)
ax3.set_xlabel("Platform Number")
ax3.set_ylabel("Usage Count")
st.pyplot(fig3)

# =============================
# 🔹 PEAK WINDOW DETECTION
# =============================

st.header("🔥 Peak Travel Window Detection")

peak_days = filtered.groupby("Date")["Passenger_Count"].sum()
top5 = peak_days.sort_values(ascending=False).head(5)

st.write("Top 5 High Demand Days:")
st.write(top5)