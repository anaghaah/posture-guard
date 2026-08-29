import subprocess
import os
import time

class AlertOverlay:
    def __init__(self, app=None):
        self.is_showing = False
        self.current_message = ""
        self.process = None

    def show(self, message):
        if not self.is_showing or self.current_message != message:
            self.hide()
            self.is_showing = True
            self.current_message = message
            
            # 1. Native macOS Notification Center alert
            safe_msg = message.replace('"', '\\"')
            script = f'display notification "Please straighten your posture: {safe_msg}" with title "⚠️ POSTURE ALERT"'
            subprocess.Popen(["osascript", "-e", script])

            # 2. Native System Sound Cue
            os.system("afplay /System/Library/Sounds/Tink.aiff &")

    def hide(self):
        if self.is_showing:
            self.is_showing = False
            self.current_message = ""
            if self.process and self.process.poll() is None:
                self.process.terminate()
                self.process = None