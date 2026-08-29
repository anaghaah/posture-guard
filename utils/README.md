**Posture Guard**
Posture Guard is a lightweight, real-time desktop application built to help maintain healthier posture and ergonomics while working at a computer. It uses a standard webcam with MediaPipe Pose and OpenCV to track posture landmarks locally on device, without streaming or storing raw video.

Whenever slouching, sitting too close to the screen, or leaning to one side is detected for more than a few seconds, the app triggers a gentle native system notification and audio chime. Session data is continuously logged to a local SQLite database and visualized through an interactive Streamlit dashboard.

**Key Features**
Instant Calibration: Automatically sets an individualized posture baseline during the first 3 seconds of a session.

**Ergonomic Tracking:**

Slouch Detection: Measures ear-to-shoulder angular shifts against the calibrated baseline.

Screen Proximity: Tracks inter-pupillary and shoulder width expansion to alert when leaning too close.

Shoulder Alignment: Monitors vertical shoulder tilt to flag uneven posture.

Smart Alerting: Uses a configurable temporal buffer (2.0s default) to prevent false alarms during normal body movement.

Native Desktop Notifications: Dispatches seamless macOS system banner alerts and audio cues.

Session Analytics: Dedicated Streamlit dashboard showing posture compliance scores, alert distribution, and angle/distance trends over time.

**Tech Stack**
Computer Vision: OpenCV, MediaPipe Pose

Data & Storage: SQLite3, Pandas

Dashboard & Charts: Streamlit, Plotly

Platform Integration: AppleScript / macOS Notification Center


**Getting Started**
1. Setup Environment
Clone the repository and set up a virtual environment:
git clone https://github.com/your-username/posture-guard.git
cd posture-guard

python3.11 -m venv venv
source venv/bin/activate

pip install -r requirements.txt

2. Run the Posture Monitor
Start the tracking engine:
python main.py

-Sit upright for the first 3 seconds while calibration reaches 100%.

-Press r in the video window at any time to recalibrate your baseline.

-Press q to safely exit the session.

3. View Analytics
Open a new terminal tab and start the dashboard:
streamlit run dashboard.py

Navigate to http://localhost:8501 to review your session metrics, health score, and trend graphs.

**License**
This project is licensed under the MIT License.