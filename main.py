import cv2
import mediapipe as mp
import time
from core.tracker import PostureTracker
from utils.notifier import AlertOverlay
from database.db_manager import DBManager

def main():
    cap = cv2.VideoCapture(0)
    if not cap.isOpened():
        print("Error: Could not open camera.")
        return

    mp_pose = mp.solutions.pose
    mp_drawing = mp.solutions.drawing_utils
    pose = mp_pose.Pose(min_detection_confidence=0.6, min_tracking_confidence=0.6)

    tracker = PostureTracker()
    overlay = AlertOverlay()
    db = DBManager()

    last_db_log_time = 0
    print("Posture Guard is starting. Sit straight for baseline calibration. Press 'r' to recalibrate, 'q' to quit.")

    while cap.isOpened():
        ret, frame = cap.read()
        if not ret:
            break

        frame = cv2.flip(frame, 1)
        h, w, _ = frame.shape
        rgb_frame = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
        results = pose.process(rgb_frame)

        if results.pose_landmarks:
            landmarks = results.pose_landmarks.landmark
            metrics = tracker.process_landmarks(landmarks, w, h)

            if metrics["calibrating"]:
                overlay.hide()
                cv2.putText(frame, f"Calibrating: {metrics['progress']}%", (30, 50),
                            cv2.FONT_HERSHEY_SIMPLEX, 0.8, (0, 255, 255), 2)
            else:
                status = metrics["status"]
                color = (0, 0, 255) if metrics["is_bad"] else (0, 255, 0)

                # Trigger alert when bad posture is maintained
                if metrics["trigger_alert"]:
                    overlay.show(status)
                elif not metrics["is_bad"]:
                    overlay.hide()

                if metrics["is_bad"] and not metrics["trigger_alert"]:
                    cv2.putText(frame, f"Alert in: {metrics['time_left']:.1f}s", (30, 90),
                                cv2.FONT_HERSHEY_SIMPLEX, 0.6, (0, 165, 255), 2)

                # Log to SQLite DB every 5 seconds
                if time.time() - last_db_log_time > 5:
                    db.log_record(status, metrics["neck_angle"], metrics["shoulder_dist"])
                    last_db_log_time = time.time()

                cv2.putText(frame, f"Status: {status}", (30, 50), cv2.FONT_HERSHEY_SIMPLEX, 0.7, color, 2)
                cv2.putText(frame, f"Neck Angle: {metrics['neck_angle']:.1f} (Base: {metrics['base_neck_angle']:.1f})",
                            (30, h - 55), cv2.FONT_HERSHEY_SIMPLEX, 0.55, (255, 255, 255), 1)
                cv2.putText(frame, f"Distance: {metrics['shoulder_dist']:.1f} (Base: {metrics['base_shoulder_dist']:.1f})",
                            (30, h - 30), cv2.FONT_HERSHEY_SIMPLEX, 0.55, (255, 255, 255), 1)

            mp_drawing.draw_landmarks(frame, results.pose_landmarks, mp_pose.POSE_CONNECTIONS)
        else:
            overlay.hide()

        cv2.imshow("Posture & Ergonomics Monitor", frame)

        key = cv2.waitKey(1) & 0xFF
        if key == ord('q'):
            break
        elif key == ord('r'):
            tracker.reset_calibration()
            overlay.hide()
            print("Recalibrating baseline...")

    overlay.hide()
    cap.release()
    cv2.destroyAllWindows()
    pose.close()

if __name__ == "__main__":
    main()