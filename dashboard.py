import streamlit as st
import sqlite3
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
from database.db_manager import DBManager

st.set_page_config(
    page_title="Posture Guard Analytics",
    page_icon="🧘",
    layout="wide"
)

st.title("🧘 Posture Guard — Ergonomics & Posture Analytics")
st.markdown("Monitor real-time session quality, ergonomic metrics, and slouching breakdown.")

# Ensure DB table exists
db = DBManager()

def load_data():
    try:
        conn = sqlite3.connect("posture_logs.db")
        query = "SELECT * FROM posture_logs ORDER BY timestamp DESC"
        df = pd.read_sql_query(query, conn)
        conn.close()
        if not df.empty:
            df['timestamp'] = pd.to_datetime(df['timestamp'])
        return df
    except Exception:
        return pd.DataFrame()

df = load_data()

if df.empty:
    st.warning("⚠️ No logs found in database. Run `python main.py` in a terminal to start recording posture sessions.")
    if st.button("🔄 Refresh"):
        st.rerun()
else:
    # Sidebar Controls
    st.sidebar.header("Controls")
    if st.sidebar.button("🔄 Refresh Data"):
        st.rerun()

    # Top Key Metrics
    total_records = len(df)
    good_posture_count = len(df[df['status'] == 'Good'])
    health_score = int((good_posture_count / total_records) * 100) if total_records > 0 else 0

    col1, col2, col3, col4 = st.columns(4)
    with col1:
        st.metric("Posture Health Score", f"{health_score}%")
    with col2:
        st.metric("Total Checkpoints", total_records)
    with col3:
        st.metric("Good Posture Logs", good_posture_count)
    with col4:
        bad_count = total_records - good_posture_count
        st.metric("Alerts Triggered", bad_count)

    st.divider()

    # Visualizations Row
    left_col, right_col = st.columns([1, 1])

    with left_col:
        st.subheader("📊 Posture Status Breakdown")
        status_counts = df['status'].value_counts().reset_index()
        status_counts.columns = ['Status', 'Count']
        
        fig_pie = px.pie(
            status_counts, 
            names='Status', 
            values='Count',
            color='Status',
            color_discrete_map={'Good': '#22c55e', 'Slouching': '#ef4444', 'Too Close': '#f97316'},
            hole=0.4
        )
        st.plotly_chart(fig_pie, use_container_width=True)

    with right_col:
        st.subheader("📈 Neck Angle & Distance Trend")
        df_sorted = df.sort_values(by='timestamp')
        fig_line = go.Figure()
        fig_line.add_trace(go.Scatter(x=df_sorted['timestamp'], y=df_sorted['neck_angle'], mode='lines', name='Neck Angle'))
        fig_line.add_trace(go.Scatter(x=df_sorted['timestamp'], y=df_sorted['shoulder_distance'], mode='lines', name='Proximity / Dist', line=dict(dash='dot')))
        fig_line.update_layout(xaxis_title="Time", yaxis_title="Metric Value", hovermode="x unified")
        st.plotly_chart(fig_line, use_container_width=True)

    # Raw Log Records Table
    st.subheader("📋 Recent Session Log History")
    st.dataframe(df.head(50), use_container_width=True)