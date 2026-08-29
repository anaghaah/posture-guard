import streamlit as st
import cv2
import mediapipe as mp
import numpy as np
import av
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import time
from streamlit_webrtc import webrtc_streamer, VideoTransformerBase, RTCConfiguration
from core.tracker import PostureTracker
from database.db_manager import DBManager

st.set_page_config(
    page_title="Posture Guard — Live AI Monitor & Analytics",
    page_icon="🧘",
    layout="wide"
)

st.title("🧘 Posture Guard — Real-Time AI Camera & Analytics")
st.markdown("Live ergonomic computer vision tracking combined with session analytics.")

# Database Initialization
db = DBManager()

# WebRTC Video Processor Class
class PostureVideoProcessor(VideoTransformerBase):
    def __init__(self):
        self.mp_pose = mp.solutions.pose
        self.pose = self.mp_pose.Pose(min_detection_confidence=0.6, min_tracking_confidence=0.6)
        self.mp_drawing = mp.solutions.drawing_utils
        self.tracker = PostureTracker()
        self.last_db_log_time = 0

    def transform(self, frame):
        img = frame.to_ndarray(format="bgr24")
        img = cv2.flip(img, 1)
        h, w, _ = img.shape
        rgb_frame = cv2.cvtColor(img, cv2.COLOR_BGR2RGB)
        results = self.pose.process(rgb_frame)

        if results.pose_landmarks:
            landmarks = results.pose_landmarks.landmark
            metrics = self.tracker.process_landmarks(landmarks, w, h)

            if metrics["calibrating"]:
                cv2.putText(img, f"Calibrating: {metrics['progress']}%", (30, 50),
                            cv2.FONT_HERSHEY_SIMPLEX, 0.8, (0, 255, 255), 2)
            else:
                status = metrics["status"]
                color = (0, 0, 255) if metrics["is_bad"] else (0, 255, 0)

                # Show live on-screen alert banner
                if metrics["trigger_alert"]:
                    cv2.rectangle(img, (20, 20), (w - 20, 75), (0, 0, 255), -1)
                    cv2.putText(img, f"ALERT: {status} - Straighten Up!", (35, 58),
                                cv2.FONT_HERSHEY_SIMPLEX, 0.75, (255, 255, 255), 2)
                else:
                    cv2.putText(img, f"Status: {status}", (30, 50), cv2.FONT_HERSHEY_SIMPLEX, 0.7, color, 2)

                # Log to DB every 5 seconds
                if time.time() - self.last_db_log_time > 5:
                    db.log_record(status, metrics["neck_angle"], metrics["shoulder_dist"])
                    self.last_db_log_time = time.time()

                cv2.putText(img, f"Neck Angle: {metrics['neck_angle']:.1f} (Base: {metrics['base_neck_angle']:.1f})",
                            (30, h - 55), cv2.FONT_HERSHEY_SIMPLEX, 0.55, (255, 255, 255), 1)
                cv2.putText(img, f"Distance: {metrics['shoulder_dist']:.1f} (Base: {metrics['base_shoulder_dist']:.1f})",
                            (30, h - 30), cv2.FONT_HERSHEY_SIMPLEX, 0.55, (255, 255, 255), 1)

            self.mp_drawing.draw_landmarks(img, results.pose_landmarks, self.mp_pose.POSE_CONNECTIONS)

        return av.VideoFrame.from_ndarray(img, format="bgr24")

# UI Layout: Live Feed and Analytics
col_cam, col_metrics = st.columns([1.1, 0.9])

with col_cam:
    st.subheader("📹 Live Camera Feed")
    st.caption("Click 'START' to grant webcam access. Sit upright for 3 seconds to calibrate.")
    webrtc_streamer(
        key="posture-guard-live",
        video_processor_factory=PostureVideoProcessor,
        rtc_configuration=RTCConfiguration({"iceServers": [{"urls": ["stun:stun.l.google.com:19302"]}]}),
        media_stream_constraints={"video": True, "audio": False},
        async_processing=True
    )

def load_data():
    try:
        import sqlite3
        conn = sqlite3.connect("posture_logs.db")
        df = pd.read_sql_query("SELECT * FROM posture_logs ORDER BY timestamp DESC", conn)
        conn.close()
        if not df.empty:
            df['timestamp'] = pd.to_datetime(df['timestamp'])
        return df
    except Exception:
        return pd.DataFrame()

df = load_data()

with col_metrics:
    st.subheader("📊 Session Health")
    if df.empty:
        st.info("Start the webcam feed to log real-time checkpoints.")
    else:
        total_records = len(df)
        good_posture_count = len(df[df['status'] == 'Good'])
        health_score = int((good_posture_count / total_records) * 100) if total_records > 0 else 0

        m1, m2 = st.columns(2)
        with m1:
            st.metric("Posture Health Score", f"{health_score}%")
        with m2:
            st.metric("Checkpoints", total_records)

        status_counts = df['status'].value_counts().reset_index()
        status_counts.columns = ['Status', 'Count']
        fig_pie = px.pie(
            status_counts,
            names='Status',
            values='Count',
            color='Status',
            color_discrete_map={'Good': '#22c55e', 'Slouching': '#ef4444', 'Too Close': '#f97316', 'Uneven Shoulders': '#eab308'},
            hole=0.4
        )
        fig_pie.update_layout(margin=dict(l=10, r=10, t=10, b=10), height=260)
        st.plotly_chart(fig_pie, use_container_width=True)

if not df.empty:
    st.divider()
    st.subheader("📈 Neck Angle & Distance Trend")
    df_sorted = df.sort_values(by='timestamp')
    fig_line = go.Figure()
    fig_line.add_trace(go.Scatter(x=df_sorted['timestamp'], y=df_sorted['neck_angle'], mode='lines', name='Neck Angle'))
    fig_line.add_trace(go.Scatter(x=df_sorted['timestamp'], y=df_sorted['shoulder_distance'], mode='lines', name='Proximity / Dist', line=dict(dash='dot')))
    fig_line.update_layout(xaxis_title="Time", yaxis_title="Metric Value", hovermode="x unified", height=280)
    st.plotly_chart(fig_line, use_container_width=True)