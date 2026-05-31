import streamlit as st
from collections import deque
import datetime
import random
import pandas as pd

# ---------------------------------------------------------
# 1. INITIALIZE DYNAMIC DATA STRUCTURES IN MEMORY
# ---------------------------------------------------------
# We scale our system to handle multiple patients dynamically.
# Each patient gets their own standalone (Queue) and (Array) tracking log.

if "patients_db" not in st.session_state:
    st.session_state.patients_db = {
        "Patient-001 (John Doe)": {"queue": deque(maxlen=5), "history": []},
        "Patient-002 (Jane Smith)": {"queue": deque(maxlen=5), "history": []},
        "Patient-003 (Alex Kim)": {"queue": deque(maxlen=5), "history": []}
    }

# ---------------------------------------------------------
# 2. TREE DECISION LOGIC FUNCTION
# ---------------------------------------------------------
def evaluate_sepsis_tree(heart_rate, temperature):
    """
    Implements the core hierarchical Decision Tree structure logic.
    """
    # Root Node Evaluation
    if heart_rate > 100:
        # Left Sub-tree Child Node Evaluation
        if temperature > 38.0:
            return "HIGH RISK", "🔴 CRITICAL: Sepsis threshold crossed. Immediate intervention required."
        else:
            return "MEDIUM RISK", "🟡 WARNING: Elevated heart rate. Increase observation frequency."
    else:
        # Right Sub-tree Child Node Evaluation
        if heart_rate > 90:
            return "MEDIUM RISK", "🟡 WARNING: Borderline heart rate detected. Monitor closely."
        else:
            return "LOW RISK", "🟢 STABLE: Normal baseline physiological parameters."


# ---------------------------------------------------------
# 3. ADVANCED DASHBOARD INTERFACE (UI)
# ---------------------------------------------------------
st.set_page_config(page_title="ICU Sepsis Guard Dashboard", layout="wide")

# Dashboard Header Block
st.markdown("<h1 style='text-align: center; color: #0F4C81;'>🏥 ICU Sepsis Guard: Real-Time Early Warning Dashboard</h1>", unsafe_allow_html=True)
st.markdown("<p style='text-align: center; font-style: italic;'>Powered by Deterministic Data Structures (FIFO Queues & Binary Decision Trees)</p>", unsafe_allow_html=True)
st.divider()

# Sidebar - Patient Selector & System Controls
st.sidebar.header("⚙️ Central Command Controls")
selected_patient = st.sidebar.selectbox("Select Target ICU Bed / Patient:", list(st.session_state.patients_db.keys()))

st.sidebar.divider()
st.sidebar.markdown("### 🛠️ Global Memory Controls")
if st.sidebar.button("🧹 Flush All Patient Data Structures", use_container_width=True):
    for pid in st.session_state.patients_db:
        st.session_state.patients_db[pid]["queue"].clear()
        st.session_state.patients_db[pid]["history"].clear()
    st.rerun()

# Extract selected patient's specific Data Structures
current_queue = st.session_state.patients_db[selected_patient]["queue"]
current_history = st.session_state.patients_db[selected_patient]["history"]


# MAIN LAYOUT SPLIT: Control Console vs Live Analytics
col_input, col_analytics = st.columns([1, 2], gap="large")

# --- LEFT COLUMN: DATA INGESTION & SENSOR SIMULATOR ---
with col_input:
    st.subheader("📥 Data Ingestion Panel")
    
    # Feature A: Manual Input Form
    with st.expander("📝 Manual Vital Sign Entry Form", expanded=True):
        with st.form(key="vital_form", clear_on_submit=False):
            hr = st.number_input("Heart Rate (BPM):", min_value=40, max_value=220, value=80)
            temp = st.number_input("Body Temp (°C):", min_value=34.0, max_value=43.0, value=37.0, step=0.1)
            bp = st.text_input("Blood Pressure (mmHg):", value="120/80")
            spo2 = st.number_input("Oxygen Saturation (SpO2 %):", min_value=50, max_value=100, value=98)
            
            submit = st.form_submit_button("Submit Form to Pipeline", use_container_width=True)
            
    # Feature B: Automated Bedside Sensor Simulator (Great for presentations!)
    st.markdown("### ⚡ Live Bedside Sensor Feed")
    sim_col1, sim_col2 = st.columns(2)
    with sim_col1:
        sim_healthy = st.button("🧬 Simulate Stable Vitals", use_container_width=True)
    with sim_col2:
        sim_critical = st.button("⚠️ Simulate Sepsis Vitals", use_container_width=True)

    # Process Ingested Data (Form or Simulator)
    triggered = False
    if submit:
        triggered = True
    elif sim_healthy:
        hr, temp, bp, spo2 = random.randint(70, 88), round(random.uniform(36.4, 37.2), 1), "115/75", random.randint(97, 100)
        triggered = True
    elif sim_critical:
        hr, temp, bp, spo2 = random.randint(105, 130), round(random.uniform(38.2, 40.5), 1), "95/60", random.randint(88, 93)
        triggered = True

    if triggered:
        timestamp = datetime.datetime.now().strftime("%H:%M:%S")
        risk_lvl, clinical_desc = evaluate_sepsis_tree(hr, temp)
        
        # Package data packet
        packet = {
            "Time": timestamp, "Heart Rate": hr, "Temperature": temp,
            "Blood Pressure": bp, "Oxygen (SpO2)": spo2, "Risk Status": risk_lvl, "Clinical Directive": clinical_desc
        }
        
        # Enqueue packet into FIFO Buffer (Maxlen=5)
        current_queue.append(packet)
        # Push packet into permanent Array/List Storage
        current_history.append(packet)
        st.success(f"Successfully processed packet at {timestamp}!")


# --- RIGHT COLUMN: CLINICAL ANALYTICS, CHARTING, AND ALERTS ---
with col_analytics:
    st.subheader(f"📊 Real-Time Diagnostic Feed: {selected_patient}")
    
    if not current_history:
        st.info("Waiting for telemetry transmission... Ingest patient vitals from the left pane to initialize monitoring pipelines.")
    else:
        # Fetch the absolute latest telemetry packet from the Queue
        latest = current_queue[-1]
        
        # 1. SMART EXECUTIVE STATUS METRICS
        m1, m2, m3, m4 = st.columns(4)
        m1.metric("Heart Rate", f"{latest['Heart Rate']} BPM", delta=f"{latest['Heart Rate'] - 75} vs baseline", delta_color="inverse")
        m2.metric("Temperature", f"{latest['Temperature']} °C", delta=f"{round(latest['Temperature'] - 37.0, 1)} vs baseline", delta_color="inverse")
        m3.metric("Blood Pressure", latest['Blood Pressure'])
        m4.metric("Oxygen (SpO2)", f"{latest['Oxygen (SpO2)']}%")
        
        # 2. DYNAMIC TREE LOGIC WARNING OVERLAY
        if latest["Risk Status"] == "HIGH RISK":
            st.error(f"### {latest['Risk Status']}\n\n**Decision Tree Path Matched:** [HR > 100 -> YES] ➡️ [Temp > 38.0°C -> YES]\n\n👉 *{latest['Clinical Directive']}*")
        elif latest["Risk Status"] == "MEDIUM RISK":
            st.warning(f"### {latest['Risk Status']}\n\n**Decision Tree Path Matched:** Threshold evaluations triggered anomalous physiological spikes.\n\n👉 *{latest['Clinical Directive']}*")
        else:
            st.success(f"### {latest['Risk Status']}\n\n**Decision Tree Path Matched:** All criteria evaluated within normal homeostatic limits.\n\n👉 *{latest['Clinical Directive']}*")
            
        st.divider()
        
        # 3. INTERACTIVE VISUAL CHARTING FROM HISTORICAL ARRAY
        st.subheader("📈 Patient Trend Lines (Historical Array Extraction)")
        history_df = pd.DataFrame(current_history)
        
        chart_tab1, chart_tab2 = st.tabs(["🫀 Heart Rate Activity", "🌡️ Thermal Fluctuations"])
        with chart_tab1:
            st.line_chart(data=history_df, x="Time", y="Heart Rate", color="#FF4B4B")
        with chart_tab2:
            st.line_chart(data=history_df, x="Time", y="Temperature", color="#0083B0")
            
        # 4. BUFFER VIEW & ARCHIVE REGISTRY SHOWCASE
        st.subheader("⏳ Live Rolling Window (FIFO Queue Monitoring Buffer)")
        st.caption("Demonstrating strict Data Structure mechanics: maxlen=5. Notice oldest records get evicted on new additions.")
        st.table(list(current_queue))
        
        st.subheader("🗄️ Master Clinical Registry (Permanent Sequential Array/List Log)")
        st.caption("Unbounded array maintaining comprehensive patient telemetry records for diagnostic tracking.")
        st.dataframe(history_df, use_container_width=True)