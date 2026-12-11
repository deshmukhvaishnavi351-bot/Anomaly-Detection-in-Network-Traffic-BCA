import sqlite3
import streamlit as st
import pandas as pd
# Connect to Database
conn = sqlite3.connect("anomaly_database.db")

# Create Cursor
cursor = conn.cursor()

# Create Table
cursor.execute("""
CREATE TABLE IF NOT EXISTS traffic_data (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    protocol TEXT,
    source_bytes INTEGER,
    destination_bytes INTEGER,
    prediction TEXT
)
""")

conn.commit()
def save_data(protocol, source, destination, prediction):
    cursor.execute("""
    INSERT INTO traffic_data
    (protocol, source_bytes, destination_bytes, prediction)
    VALUES (?, ?, ?, ?)
    """, (protocol, source, destination, prediction))
    conn.commit()


import joblib
import matplotlib.pyplot as plt
st.set_page_config(
    page_title="Network Security System",
    page_icon="🛡️",
    layout="centered"
)

# Custom Design
st.markdown("""
<style>
.stApp {
    background: linear-gradient(135deg, #071b33, #123c5a);
    color: white;
}
h1, h2, h3, p, label {
    color: white !important;
}
.welcome {
    text-align: center;
    padding: 35px 15px;
    border: 1px solid #4da6ff;
    border-radius: 18px;
    background: rgba(255,255,255,0.08);
}
</style>
""", unsafe_allow_html=True)


# WELCOME PAGE
if "started" not in st.session_state:
    st.session_state.started = False

if not st.session_state.started:

    st.markdown("""
    <div class="welcome">
        <h1>🛡️ Network Security System</h1>
        <h2>ANOMALY DETECTION IN NETWORK TRAFFIC</h2>
        <p>Welcome to our Machine Learning Project!</p>
        <p>Detect unusual and suspicious network traffic.</p>
        <p>Protect your network with intelligent detection.</p>
    </div>
    """, unsafe_allow_html=True)

    st.info("Developed using Python, Streamlit and Random Forest.")

    if st.button("Get Started", key="start_btn"):
        st.session_state.started = True
        st.rerun()

else:

    # NETWORK TRAFFIC DASHBOARD
    st.title("🔍 Network Traffic Detection")

    st.header("📊 Network Traffic Dashboard")

    data_count = pd.read_csv("dataset.csv")

    total = len(data_count)
    normal = len(data_count[data_count["label"] == "Normal"])
    anomaly = len(data_count[data_count["label"] == "Anomaly"])

    col1, col2, col3 = st.columns(3)

    col1.metric("Total Traffic", total)
    col2.metric("Normal Traffic", normal)
    col3.metric("Anomaly Traffic", anomaly)

    st.subheader("Traffic Distribution")

    chart_data = pd.DataFrame({
        "Traffic Type": ["Normal", "Anomaly"],
        "Count": [normal, anomaly]
    })

    st.bar_chart(chart_data.set_index("Traffic Type"))

    # TRAFFIC PREDICTION
    st.divider()
    st.header("🔍 Network Traffic Prediction")

    duration = st.number_input(
        "Duration", min_value=0.0, value=10.0,
        key="duration_input"
    )

    src_bytes = st.number_input(
        "Source Bytes", min_value=0, value=500,
        key="source_input"
    )

    dst_bytes = st.number_input(
        "Destination Bytes", min_value=0, value=700,
        key="destination_input"
    )

    protocol = st.selectbox(
        "Protocol", ["TCP", "UDP"],
        key="protocol_input"
    )

    if st.button("Analyze Traffic", key="final_analyze_btn"):

        try:
            model = joblib.load("model.pkl")

            protocol_value = 0 if protocol == "TCP" else 1

            new_data = pd.DataFrame(
                [[duration, src_bytes, dst_bytes, protocol_value]],
                columns=[
                    "duration", "src_bytes",
                    "dst_bytes", "protocol"
                ]
            )

            prediction = model.predict(new_data)

            if prediction[0] == 1:
                result = "Anomaly"
                st.error("🚨 Anomaly Detected!")
            else:
                result = "Normal"
                st.success("✅ Normal Network Traffic")

            # SAVE RESULT IN DATABASE
            save_data(protocol, src_bytes, dst_bytes, result)

            st.success("Prediction saved in Database!")

        except Exception as e:
            st.error(f"Error: {e}")

    # DATABASE RECORDS
    st.divider()
    st.header("🗄️ Database Records")

    records = pd.read_sql_query(
        "SELECT * FROM traffic_data",
        conn
    )

    st.dataframe(records)

    # BACK BUTTON
    if st.button("⬅️ Back to Welcome Page", key="back_btn"):
        st.session_state.started = False
        st.rerun()
