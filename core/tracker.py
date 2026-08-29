import time
from core.metrics import calculate_angle, calculate_distance

class PostureTracker:
    def __init__(self):
        self.calibration_frames = 60
        self.calibration_count = 0
        self.calibrated = False

        self.base_neck_angle = 0.0
        self.base_shoulder_distance = 0.0
        self.base_eye_distance = 0.0

        # Tolerances
        self.neck_slouch_tolerance = 10.0
        self.proximity_factor = 1.20       # 20% closer triggers Too Close
        self.shoulder_tilt_tolerance = 25

        # Buffer parameter
        self.bad_posture_buffer_seconds = 2.0
        self.bad_posture_start_time = None

    def reset_calibration(self):
        self.calibrated = False
        self.calibration_count = 0
        self.base_neck_angle = 0.0
        self.base_shoulder_distance = 0.0
        self.base_eye_distance = 0.0
        self.bad_posture_start_time = None

    def process_landmarks(self, landmarks, frame_width, frame_height):
        # Landmarks: 2 = left eye, 5 = right eye, 7 = left ear, 8 = right ear, 11 = left shoulder, 12 = right shoulder
        left_eye = (int(landmarks[2].x * frame_width), int(landmarks[2].y * frame_height))
        right_eye = (int(landmarks[5].x * frame_width), int(landmarks[5].y * frame_height))
        left_ear = (int(landmarks[7].x * frame_width), int(landmarks[7].y * frame_height))
        right_ear = (int(landmarks[8].x * frame_width), int(landmarks[8].y * frame_height))
        left_shoulder = (int(landmarks[11].x * frame_width), int(landmarks[11].y * frame_height))
        right_shoulder = (int(landmarks[12].x * frame_width), int(landmarks[12].y * frame_height))

        # Metrics calculations
        left_angle = calculate_angle(left_shoulder, left_ear)
        right_angle = calculate_angle(right_shoulder, right_ear)
        avg_neck_angle = (left_angle + right_angle) / 2.0

        shoulder_dist = calculate_distance(left_shoulder, right_shoulder)
        eye_dist = calculate_distance(left_eye, right_eye)
        shoulder_tilt = abs(left_shoulder[1] - right_shoulder[1])

        # Calibration Phase
        if not self.calibrated:
            self.base_neck_angle += avg_neck_angle
            self.base_shoulder_distance += shoulder_dist
            self.base_eye_distance += eye_dist
            self.calibration_count += 1

            if self.calibration_count >= self.calibration_frames:
                self.base_neck_angle /= self.calibration_frames
                self.base_shoulder_distance /= self.calibration_frames
                self.base_eye_distance /= self.calibration_frames
                self.calibrated = True

            return {
                "calibrating": True,
                "progress": int((self.calibration_count / self.calibration_frames) * 100),
                "neck_angle": avg_neck_angle,
                "shoulder_dist": shoulder_dist
            }

        # Active Monitoring Phase
        reasons = []
        if avg_neck_angle > (self.base_neck_angle + self.neck_slouch_tolerance):
            reasons.append("Slouching")

        # Check proximity via shoulder distance OR eye distance
        if (shoulder_dist > (self.base_shoulder_distance * self.proximity_factor)) or \
           (eye_dist > (self.base_eye_distance * self.proximity_factor)):
            reasons.append("Too Close")

        if shoulder_tilt > self.shoulder_tilt_tolerance:
            reasons.append("Uneven Shoulders")

        is_bad = len(reasons) > 0
        current_time = time.time()
        trigger_alert = False
        time_left = 0.0

        if is_bad:
            if self.bad_posture_start_time is None:
                self.bad_posture_start_time = current_time
            duration_bad = current_time - self.bad_posture_start_time
            time_left = max(0.0, self.bad_posture_buffer_seconds - duration_bad)

            if duration_bad >= self.bad_posture_buffer_seconds:
                trigger_alert = True
        else:
            self.bad_posture_start_time = None

        return {
            "calibrating": False,
            "status": " | ".join(reasons) if is_bad else "Good",
            "is_bad": is_bad,
            "trigger_alert": trigger_alert,
            "time_left": time_left,
            "neck_angle": avg_neck_angle,
            "shoulder_dist": shoulder_dist,
            "base_neck_angle": self.base_neck_angle,
            "base_shoulder_dist": self.base_shoulder_distance
        }