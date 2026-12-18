from modules.prediction import predict_occupancy
import time
import sqlite3
import streamlit as st
import pandas as pd
import plotly.express as px
import json
from modules.energy_prediction import predict_energy
from pathlib import Path
import streamlit.components.v1 as components
from modules.live_updates import update_occupancy

from modules.live_updates import simulate_live_occupancy
from streamlit_autorefresh import st_autorefresh

from modules.occupancy import load_campus_data, occupancy_status, load_energy_data

from modules.database import create_history_table, save_occupancy_history, DB_FILE


st.set_page_config(page_title="LNCT Smart Campus Digital Twin", page_icon="🏫", layout="wide")
st.title("🏫 LNCT – AI Digital Twin for Smart Campus")
st.caption("Prototype dashboard | Sample occupancy data — not live LNCT measurements")
create_history_table()

st_autorefresh(
    interval=10000,
    key="campus_auto_refresh"
)



df = load_campus_data()
energy_df = load_energy_data()
total_energy = energy_df["electricity_kwh"].sum()
predicted_energy = predict_energy(energy_df)

st.subheader("🤖 AI-Based Energy Prediction")

st.metric(
    "Predicted Next Energy Value",
    f"{predicted_energy:.2f} kWh"
)

st.subheader("📈 Demo Energy Prediction Graph")

energy_comparison = pd.DataFrame({
    "Type": ["Current Total Energy", "Demo Predicted Value"],
    "Energy (kWh)": [
        total_energy,
        predicted_energy
    ]
})

fig = px.bar(
    energy_comparison,
    x="Type",
    y="Energy (kWh)",
    color="Type",
    title="Current vs Demo Predicted Energy"
)

st.plotly_chart(fig, use_container_width=True)


st.subheader("⚡ Smart Energy Monitoring")

st.dataframe(
    energy_df,
    use_container_width=True
)
total_energy = energy_df["electricity_kwh"].sum()

st.metric(
    "Total Campus Energy Consumption",
    f"{total_energy:,.2f} kWh"
)
st.subheader("⚡ Area-wise Energy Consumption")

energy_chart = px.bar(
    energy_df,
    x="area_name",
    y="electricity_kwh",
    color="category",
    title="Electricity Consumption by Campus Area",
    labels={
        "area_name": "Campus Area",
        "electricity_kwh": "Energy (kWh)",
        "category": "Category"
    }
)

st.plotly_chart(energy_chart, use_container_width=True)
st.subheader("🏆 Top 5 Energy Consuming Areas")

top_energy = (
    energy_df.sort_values(
        "electricity_kwh",
        ascending=False
    ).head(5)
)

fig = px.bar(
    top_energy,
    x="area_name",
    y="electricity_kwh",
    color="category",
    title="Top 5 Areas by Energy Consumption",
    labels={
        "area_name": "Campus Area",
        "electricity_kwh": "Energy (kWh)"
    }
)

st.plotly_chart(fig, use_container_width=True)

st.subheader("🌱 Top 5 Energy Efficient Areas")

low_energy = (
    energy_df.sort_values(
        "electricity_kwh",
        ascending=True
    ).head(5)
)

fig = px.bar(
    low_energy,
    x="area_name",
    y="electricity_kwh",
    color="category",
    title="Top 5 Lowest Energy Consuming Areas",
    labels={
        "area_name": "Campus Area",
        "electricity_kwh": "Energy (kWh)"
    }
)

st.plotly_chart(fig, use_container_width=True)

st.subheader("💡 Smart Energy Saving Recommendations")

average_energy = energy_df["electricity_kwh"].mean()

for _, row in energy_df.iterrows():
    if row["electricity_kwh"] > average_energy:
        st.warning(
            f"{row['area_name']}: Energy consumption is above "
            f"campus average. Consider switching off unused lights "
            f"and equipment."
        )

st.subheader("🌿 Estimated Energy Saving Potential")

saving_percentage = 15

potential_saving = (
    energy_df["electricity_kwh"].sum()
    * saving_percentage / 100
)

remaining_energy = (
    energy_df["electricity_kwh"].sum()
    - potential_saving
)

col1, col2, col3 = st.columns(3)

col1.metric(
    "Current Energy",
    f"{total_energy:.2f} kWh"
)

col2.metric(
    "Potential Saving",
    f"{potential_saving:.2f} kWh",
    "15%"
)

col3.metric(
    "Estimated Energy After Saving",
    f"{remaining_energy:.2f} kWh"
)

st.subheader("📊 Category-wise Energy Consumption")

category_energy = (
    energy_df.groupby("category")["electricity_kwh"]
    .sum()
    .reset_index()
)

fig = px.pie(
    category_energy,
    names="category",
    values="electricity_kwh",
    title="Energy Consumption Distribution by Category",
    hole=0.4
)

st.plotly_chart(fig, use_container_width=True)

st.subheader("🏆 Highest Energy Consuming Category")

highest_category = category_energy.loc[
    category_energy["electricity_kwh"].idxmax()
]

st.metric(
    "Highest Energy Category",
    highest_category["category"]
)

st.write(
    "Total Consumption:",
    f"{highest_category['electricity_kwh']:.2f} kWh"
)

st.subheader("📋 Campus Energy Consumption Ranking")

energy_ranking = energy_df.sort_values(
    "electricity_kwh",
    ascending=False
).reset_index(drop=True)

energy_ranking.index = energy_ranking.index + 1

st.dataframe(
    energy_ranking,
    use_container_width=True
)


if "last_history_save" not in st.session_state:
    st.session_state.last_history_save = 0



current_time = time.time()

if current_time - st.session_state.last_history_save >= 60:
    save_occupancy_history()
    st.session_state.last_history_save = current_time
    
with sqlite3.connect(DB_FILE) as conn:
    history_df = pd.read_sql_query(
        "SELECT * FROM occupancy_history ORDER BY recorded_at DESC",
        conn
    )

    st.subheader("📊 Occupancy History")

    st.write("Total history records:", len(history_df))

st.dataframe(history_df, use_container_width=True)
if not history_df.empty:
    col1, col2, col3 = st.columns(3)

    col1.metric("Total Records", len(history_df))

    col2.metric(
        "Average Occupancy",
        f"{history_df['occupancy_pct'].mean():.1f}%"
    )

    col3.metric(
        "Maximum Occupancy",
        f"{history_df['current_occupancy'].max()} Students"
    )
if not history_df.empty:
    st.subheader("📊 Area-wise Average Occupancy")

    avg_area_occupancy = (
        history_df.groupby("area_name")["occupancy_pct"]
        .mean()
        .reset_index()
    )

    fig = px.bar(
        avg_area_occupancy,
        x="area_name",
        y="occupancy_pct",
        title="Average Occupancy by Campus Area",
        labels={
            "area_name": "Campus Area",
            "occupancy_pct": "Average Occupancy (%)"
        }
    )

    st.plotly_chart(fig, use_container_width=True)

if not history_df.empty:
    st.subheader("🏆 Top 5 Most Occupied Campus Areas")

    peak_occupancy = (
        history_df.groupby("area_name")["current_occupancy"]
        .max()
        .reset_index()
        .sort_values("current_occupancy", ascending=False)
        .head(5)
    )

    fig = px.bar(
        peak_occupancy,
        x="area_name",
        y="current_occupancy",
        title="Top 5 Campus Areas by Peak Occupancy",
        labels={
            "area_name": "Campus Area",
            "current_occupancy": "Maximum Students"
        }
    )

    st.plotly_chart(fig, use_container_width=True)

if not history_df.empty:
    st.subheader("📉 Top 5 Least Occupied Campus Areas")

    low_occupancy = (
        history_df.groupby("area_name")["occupancy_pct"]
        .mean()
        .reset_index()
        .sort_values("occupancy_pct", ascending=True)
        .head(5)
    )

    fig = px.bar(
        low_occupancy,
        x="area_name",
        y="occupancy_pct",
        title="Top 5 Least Occupied Campus Areas",
        labels={
            "area_name": "Campus Area",
            "occupancy_pct": "Average Occupancy (%)"
        }
    )

    st.plotly_chart(fig, use_container_width=True)
if not history_df.empty:
    st.subheader("🔍 Compare Campus Areas")

    selected_areas = st.multiselect(
        "Select areas to compare",
        history_df["area_name"].unique()
    )

    if selected_areas:
        compare_df = history_df[
            history_df["area_name"].isin(selected_areas)
        ]

        compare_avg = (
            compare_df.groupby("area_name")["occupancy_pct"]
            .mean()
            .reset_index()
        )

        fig = px.bar(
            compare_avg,
            x="area_name",
            y="occupancy_pct",
            title="Campus Area Occupancy Comparison"
        )

        st.plotly_chart(fig, use_container_width=True)
               
if not history_df.empty:
    st.subheader("📈 Occupancy Trend")

    selected_area = st.selectbox(
        "Select Campus Area",
        history_df["area_name"].unique()
    )

    area_history = history_df[
        history_df["area_name"] == selected_area
    ].sort_values("recorded_at")

    fig = px.line(
    area_history.tail(30),
    x="recorded_at",
    y="current_occupancy",
    markers=True,
    title=f"{selected_area} Occupancy Trend"
    )

    fig.update_layout(
    xaxis_title="Time",
    yaxis_title="Number of Students",
    xaxis_tickangle=-45
    )
    st.plotly_chart(fig, use_container_width=True)

else:
    st.info("No occupancy history available yet.")

    
df["status"] = df.apply(lambda r: occupancy_status(r["occupancy_pct"]), axis=1)
predicted_df = predict_occupancy(df, target_hour=14)


# Prepare database data for 3D campus
positions = [
    (-18, -12), (-6, -12), (6, -12), (18, -12),
    (-18, 3), (-6, 3), (6, 3), (18, 3),
    (-18, 18), (-6, 18), (6, 18), (18, 18),
    (0, 32)
]

campus_records = []

for (_, row), (x, z) in zip(df.iterrows(), positions):
    campus_records.append({
        "name": row["area_name"],
        "type": row["area_type"],
        "people": int(row["current_occupancy"]),
        "capacity": int(row["capacity"]),
        "x": x,
        "z": z
    })

html_path = Path(__file__).parent / "assets" / "campus" / "campus_3d.html"

html_code = html_path.read_text(encoding="utf-8")
html_code = html_code.replace(
    "__CAMPUS_DATA__",
    json.dumps(campus_records)
)

st.subheader("🏫 Interactive 3D Campus")
components.html(html_code, height=700, scrolling=False)
st.caption("Illustrative 3D campus layout | Click buildings to view occupancy")


with st.sidebar:
    st.header("Campus filters")
    categories = ["All"] + sorted(df["category"].unique().tolist())
    selected = st.selectbox("Select campus zone", categories)
    show_sample_note = st.checkbox("Show sample-data notice", value=True)

view = df if selected == "All" else df[df["category"] == selected]
total_capacity = int(view["capacity"].sum())
total_people = int(view["current_occupancy"].sum())
occupancy_rate = (total_people / total_capacity * 100) if total_capacity else 0
available = total_capacity - total_people

c1, c2, c3, c4 = st.columns(4)
c1.metric("Areas monitored", len(view))
c2.metric("Estimated people", f"{total_people:,}")
c3.metric("Total capacity", f"{total_capacity:,}")
c4.metric("Occupancy rate", f"{occupancy_rate:.1f}%")

st.divider()
st.header("📊 Campus Performance Overview")

avg_occupancy = df["occupancy_pct"].mean()
available_capacity = int(
    (df["capacity"] - df["current_occupancy"]).sum()
)
attention_areas = int(
    (df["occupancy_pct"] >= 80).sum()
)

p1, p2, p3 = st.columns(3)

p1.metric(
    "Average Occupancy",
    f"{avg_occupancy:.1f}%"
)

p2.metric(
    "Available Capacity",
    f"{available_capacity:,} Students"
)

p3.metric(
    "Areas Requiring Attention",
    attention_areas
)

st.subheader("🚦 Campus Capacity Monitoring")

status_counts = view["status"].value_counts()

s1, s2, s3, s4 = st.columns(4)

s1.metric("🟢 Normal", int(status_counts.get("Normal", 0)))
s2.metric("🟡 Busy", int(status_counts.get("Busy", 0)))
s3.metric("🟠 Near Capacity", int(status_counts.get("Near capacity", 0)))
s4.metric("🔴 Full", int(status_counts.get("Full", 0)))



st.divider()
left, right = st.columns([1.25, 1])
with left:
    st.subheader("Area-wise occupancy")
    fig = px.bar(view.sort_values("occupancy_pct", ascending=False),
                 x="area_name", y="occupancy_pct", color="status",
                 hover_data=["area_type", "current_occupancy", "capacity"],
                 labels={"area_name":"Campus area", "occupancy_pct":"Occupancy (%)", "status":"Status"},
                 color_discrete_map={"Normal":"#16a34a", "Busy":"#eab308", "Near capacity":"#ea580c", "Full":"#dc2626"})
    fig.update_layout(xaxis_tickangle=-30, yaxis_range=[0, 110], height=420)
    st.plotly_chart(fig, use_container_width=True)

with right:
    st.subheader("Occupancy by campus category")
    pie = view.groupby("category", as_index=False)["current_occupancy"].sum()
    fig2 = px.pie(pie, names="category", values="current_occupancy", hole=0.45)
    st.plotly_chart(fig2, use_container_width=True)


st.divider()
st.header("🤖 AI Occupancy Prediction")
st.caption("Demo prediction for 2:00 PM using simulated training data")

fig_prediction = px.bar(
    predicted_df,
    x="area_name",
    y="predicted_occupancy",
    color="predicted_occupancy",
    labels={
        "area_name": "Campus Area",
        "predicted_occupancy": "Predicted People"
    },
    title="Predicted Occupancy Area-wise"
)

fig_prediction.update_layout(
    xaxis_tickangle=-30,
    height=400
)

st.plotly_chart(fig_prediction, use_container_width=True)

st.dataframe(
    predicted_df[
        ["area_name", "current_occupancy", "predicted_occupancy"]
    ],
    use_container_width=True,
    hide_index=True
)


st.subheader("Campus area status")
display = view[["area_id","area_name","area_type","capacity","current_occupancy","occupancy_pct","status"]].copy()
display.columns = ["ID","Area","Type","Capacity","People (sample)","Occupancy %","Status"]
st.dataframe(display, use_container_width=True, hide_index=True)

alerts = view[view["occupancy_pct"] >= 80]
st.subheader("⚠️ Capacity alerts")
if alerts.empty:
    st.success("No areas are above 80% occupancy in this sample.")
else:
    for _, row in alerts.iterrows():
        st.warning(f'{row["area_name"]}: {row["occupancy_pct"]:.1f}% occupied ({row["current_occupancy"]}/{row["capacity"]})')

if show_sample_note:
    st.info("Important: All figures currently come from illustrative sample data. They do not represent verified real-time occupancy at LNCT.")



# ---------------- ENERGY ANALYTICS ----------------

energy_df = load_energy_data()

energy_view = (
    energy_df
    if selected == "All"
    else energy_df[energy_df["category"] == selected]
)

st.divider()
st.header("⚡ Energy Analytics")
st.caption("Electricity consumption analysis using illustrative sample data")

total_energy = energy_view["electricity_kwh"].sum()
average_energy = energy_view["electricity_kwh"].mean()

e1, e2 = st.columns(2)

e1.metric("Total Electricity Consumption", f"{total_energy:,.1f} kWh")
e2.metric("Average Consumption per Area", f"{average_energy:,.1f} kWh")

st.subheader("Area-wise Electricity Consumption")

energy_chart = px.bar(
    energy_view.sort_values("electricity_kwh", ascending=False),
    x="area_name",
    y="electricity_kwh",
    color="electricity_kwh",
    labels={
        "area_name": "Campus Area",
        "electricity_kwh": "Electricity (kWh)"
    }
)

energy_chart.update_layout(
    xaxis_tickangle=-30,
    height=420
)

st.plotly_chart(energy_chart, use_container_width=True)

st.subheader("Energy Consumption Details")
st.dataframe(energy_view, use_container_width=True, hide_index=True)

st.info("Energy figures are illustrative sample data, not verified live electricity readings.")



# Automatic Live Occupancy Simulation

st.divider()
st.header("🔴 Live Occupancy Simulation")

st.caption("Simulate automatic occupancy changes across campus areas.")

if st.button("▶ Run Live Simulation"):
    simulate_live_occupancy()
    st.success("Live occupancy updated successfully!")
    st.rerun()




# Manual Occupancy Update
st.divider()
st.header("📝 Manual Occupancy Update")

st.caption("Update the current student count for any campus area.")

area_options = df["area_id"].tolist()

selected_area_id = st.selectbox(
    "Select Campus Area",
    area_options,
    format_func=lambda x: df.loc[
        df["area_id"] == x, "area_name"
    ].iloc[0],
    key="occupancy_area_select"
)

area_row = df[df["area_id"] == selected_area_id].iloc[0]

capacity = int(area_row["capacity"])
current_count = int(area_row["current_occupancy"])

new_count = st.number_input(
    "Enter New Occupancy",
    min_value=0,
    max_value=capacity,
    value=current_count,
    step=1,
    key="manual_occupancy_input"
    
)
 
if st.button("Update Occupancy",key="save_manual_occupancy"):
    success, message = update_occupancy(
        selected_area_id,
        int(new_count)
    )

    if success:
        st.success(message)
        st.rerun()
    else:
        st.error(message)

st.divider()

st.subheader("📥 Download Campus Occupancy Report")

report_df = df[
    [
        "area_name",
        "category",
        "current_occupancy",
        "capacity",
        "occupancy_pct"
    ]
]

csv_data = report_df.to_csv(index=False).encode("utf-8")

st.download_button(
    label="Download Occupancy Report",
    data=csv_data,
    file_name="LNCT_Occupancy_Report.csv",
    mime="text/csv"
)

