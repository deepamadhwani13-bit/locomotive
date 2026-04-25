import cv2
import mediapipe as mp
import pyautogui
import math
import time

# PyAutoGUI settings
pyautogui.FAILSAFE = False
screen_w, screen_h = pyautogui.size()

# MediaPipe setup
mp_face_mesh = mp.solutions.face_mesh
face_mesh = mp_face_mesh.FaceMesh(refine_landmarks=True, min_detection_confidence=0.5, min_tracking_confidence=0.5)

# Variables for smoothing cursor movement
prev_x, prev_y = 0, 0
smooth_factor = 0.5  # Adjust between 0.1 (smooth but laggy) and 1.0 (fast but jittery)

# Eye landmarks
LEFT_EYE = [362, 385, 387, 263, 373, 380]
RIGHT_EYE = [33, 160, 158, 133, 153, 144]

# Blink state variables
last_click_time = 0
click_cooldown = 1.0  # seconds between clicks to avoid double clicks

def get_distance(p1, p2):
    """Calculate euclidean distance between two points."""
    return math.hypot(p1.x - p2.x, p1.y - p2.y)

def get_ear(landmarks, eye_indices):
    """Calculate Eye Aspect Ratio to detect blinks."""
    # Vertical distances
    v1 = get_distance(landmarks[eye_indices[1]], landmarks[eye_indices[5]])
    v2 = get_distance(landmarks[eye_indices[2]], landmarks[eye_indices[4]])
    # Horizontal distance
    h = get_distance(landmarks[eye_indices[0]], landmarks[eye_indices[3]])
    # EAR formula
    ear = (v1 + v2) / (2.0 * h)
    return ear

def process_frame(frame):
    """
    Process a video frame: find face, move cursor with nose, detect blinks.
    """
    global prev_x, prev_y, last_click_time

    frame = cv2.flip(frame, 1)  # Mirror frame
    rgb_frame = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
    results = face_mesh.process(rgb_frame)

    frame_h, frame_w, _ = frame.shape

    if results.multi_face_landmarks:
        landmarks = results.multi_face_landmarks[0].landmark
        
        # 1. Cursor Movement using Nose Tip (Landmark 1)
        nose_x = landmarks[1].x
        nose_y = landmarks[1].y
        
        # Map normalized coordinates to screen dimensions
        # Adjusting scale to require less head movement (sensitivity mapping)
        target_x = int(nose_x * screen_w * 1.5 - (screen_w * 0.25))
        target_y = int(nose_y * screen_h * 1.5 - (screen_h * 0.25))
        
        # Clamp to screen bounds
        target_x = max(0, min(screen_w - 1, target_x))
        target_y = max(0, min(screen_h - 1, target_y))
        
        # Smooth movement
        curr_x = prev_x + (target_x - prev_x) * smooth_factor
        curr_y = prev_y + (target_y - prev_y) * smooth_factor
        
        pyautogui.moveTo(curr_x, curr_y)
        prev_x, prev_y = curr_x, curr_y
        
        # 2. Blink Detection for Clicking
        left_ear = get_ear(landmarks, LEFT_EYE)
        right_ear = get_ear(landmarks, RIGHT_EYE)
        avg_ear = (left_ear + right_ear) / 2.0
        
        # Draw EAR on screen for debugging
        cv2.putText(frame, f"EAR: {avg_ear:.2f}", (10, 30), cv2.FONT_HERSHEY_SIMPLEX, 0.7, (0, 255, 0), 2)
        
        # Blink threshold (might need adjustment per user)
        if avg_ear < 0.20:
            current_time = time.time()
            if current_time - last_click_time > click_cooldown:
                pyautogui.click()
                print("Blink detected! Mouse clicked.")
                last_click_time = current_time
                cv2.putText(frame, "CLICK!", (10, 70), cv2.FONT_HERSHEY_SIMPLEX, 1, (0, 0, 255), 2)
                
        # Draw a dot on the nose
        nx, ny = int(nose_x * frame_w), int(nose_y * frame_h)
        cv2.circle(frame, (nx, ny), 5, (255, 0, 0), -1)

    return frame
