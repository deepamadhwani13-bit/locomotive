import cv2
import time
import math
import pyttsx3
import threading
import pyautogui
import tkinter as tk
from tkinter import font
import mediapipe as mp
import speech_recognition as sr
import google.generativeai as genai

# ==========================================
# CONFIGURATION & INITIALIZATION
# ==========================================
pyautogui.FAILSAFE = True # Failsafe: move mouse to corners to abort!
pyautogui.PAUSE = 0.01

GEMINI_API_KEY = "AIzaSyA5fZwqauZ-TiqYsGc3vefWmNTFCZJk400"
genai.configure(api_key=GEMINI_API_KEY)
ai_model = genai.GenerativeModel('gemini-2.5-flash')

mp_face_mesh = mp.solutions.face_mesh
face_mesh = mp_face_mesh.FaceMesh(refine_landmarks=True, min_detection_confidence=0.6, min_tracking_confidence=0.6)

# Globals
current_mode = "smart" # 'voice', 'face', 'smart', 'none'
is_running = True
screen_w, screen_h = pyautogui.size()

# ==========================================
# HELPER FUNCTIONS
# ==========================================
def speak(text, ui_callback=None):
    if ui_callback:
        ui_callback(f"System: {text}")
    print(f"[System]: {text}")
    try:
        engine = pyttsx3.init()
        engine.setProperty('rate', 160)
        engine.say(text)
        engine.runAndWait()
    except Exception as e:
        print(f"TTS Error: {e}")

def get_ai_response(prompt):
    try:
        response = ai_model.generate_content(prompt)
        return response.text.strip()
    except Exception as e:
        print(f"AI Error: {e}")
        return "I'm having trouble connecting to my brain right now."

def calculate_distance(p1, p2):
    return math.sqrt((p1.x - p2.x)**2 + (p1.y - p2.y)**2)

def get_ear(eye, landmarks):
    # eye points: [left, top_left, top_right, right, bottom_right, bottom_left]
    h1 = calculate_distance(landmarks[eye[1]], landmarks[eye[5]])
    h2 = calculate_distance(landmarks[eye[2]], landmarks[eye[4]])
    w = calculate_distance(landmarks[eye[0]], landmarks[eye[3]])
    if w == 0: return 0
    return (h1 + h2) / (2.0 * w)

RIGHT_EYE = [33, 160, 158, 133, 153, 144]
LEFT_EYE = [362, 385, 387, 263, 373, 380]

# ==========================================
# UI CLASS
# ==========================================
class LocomotiveApp:
    def __init__(self, root):
        self.root = root
        self.root.title("Locomotive Disability Interface")
        self.root.geometry("600x700")
        self.root.configure(bg="#F5F5DC") # Beige background
        
        self.custom_font = font.Font(family="Helvetica", size=16, weight="bold")
        
        # Status Label
        self.status_var = tk.StringVar()
        self.status_var.set("Initializing System...")
        self.status_label = tk.Label(root, textvariable=self.status_var, font=("Helvetica", 14), bg="#FFF8E7", fg="#374151", wraplength=550, pady=20, borderwidth=2, relief="groove")
        self.status_label.pack(fill="x", padx=20, pady=20)
        
        # Mode Display Label
        self.mode_var = tk.StringVar()
        self.mode_var.set("Current Mode: SMART")
        self.mode_label = tk.Label(root, textvariable=self.mode_var, font=("Helvetica", 18, "bold"), bg="#F5F5DC", fg="#D97706")
        self.mode_label.pack(pady=10)
        
        # Buttons
        self.btn_voice = tk.Button(root, text="🎤 Voice Mode", font=self.custom_font, bg="#22C55E", fg="white", height=2, command=lambda: self.set_mode("voice"))
        self.btn_voice.pack(fill="x", padx=40, pady=10)
        
        self.btn_face = tk.Button(root, text="👁️ Face Mode", font=self.custom_font, bg="#3B82F6", fg="white", height=2, command=lambda: self.set_mode("face"))
        self.btn_face.pack(fill="x", padx=40, pady=10)
        
        self.btn_smart = tk.Button(root, text="🧠 Smart Mode", font=self.custom_font, bg="#F59E0B", fg="white", height=2, command=lambda: self.set_mode("smart"))
        self.btn_smart.pack(fill="x", padx=40, pady=10)
        
        self.btn_exit = tk.Button(root, text="❌ Exit Application", font=self.custom_font, bg="#EF4444", fg="white", height=2, command=self.exit_app)
        self.btn_exit.pack(fill="x", padx=40, pady=30)
        
        # Start Threads
        self.start_threads()
        
    def update_status(self, text):
        # Update UI safely from threads
        self.root.after(0, lambda: self.status_var.set(text))
        
    def set_mode(self, mode):
        global current_mode
        current_mode = mode
        self.mode_var.set(f"Current Mode: {mode.upper()}")
        self.update_status(f"Switched to {mode.upper()} mode.")
        if mode == "voice":
            self.mode_label.config(fg="#22C55E")
        elif mode == "face":
            self.mode_label.config(fg="#3B82F6")
        elif mode == "smart":
            self.mode_label.config(fg="#F59E0B")
            
    def exit_app(self):
        global is_running
        is_running = False
        self.update_status("Shutting down... Please wait.")
        self.root.after(1500, self.root.destroy)

    def start_threads(self):
        threading.Thread(target=self.face_control_loop, daemon=True).start()
        threading.Thread(target=self.voice_control_loop, daemon=True).start()
        speak("System initialized. Smart mode is active. You can speak commands, or use your nose to move the mouse.", self.update_status)

    # ==========================================
    # THREAD 1: FACE GESTURE CONTROL (NOSE + BLINK)
    # ==========================================
    def face_control_loop(self):
        global is_running, current_mode, screen_w, screen_h
        cap = cv2.VideoCapture(0)
        
        # Smoothing variables
        smooth_factor = 0.5
        prev_x, prev_y = screen_w // 2, screen_h // 2
        
        # Blink tracking variables
        blink_threshold = 0.22 # Sensitivity
        blink_frames = 0
        blink_cooldown = 0
        
        while is_running:
            # Only process camera if in face or smart mode
            if current_mode not in ["face", "smart"]:
                time.sleep(0.5)
                continue
                
            ret, frame = cap.read()
            if not ret:
                time.sleep(0.1)
                continue
                
            frame = cv2.flip(frame, 1)
            h, w, _ = frame.shape
            rgb_frame = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
            results = face_mesh.process(rgb_frame)
            
            if results.multi_face_landmarks:
                landmarks = results.multi_face_landmarks[0].landmark
                
                # 1. CURSOR MOVEMENT (Nose tip: Landmark 4)
                nose = landmarks[4]
                target_x = int(nose.x * screen_w)
                target_y = int(nose.y * screen_h)
                
                # Apply smoothing
                curr_x = int(prev_x + (target_x - prev_x) * smooth_factor)
                curr_y = int(prev_y + (target_y - prev_y) * smooth_factor)
                
                try:
                    pyautogui.moveTo(curr_x, curr_y)
                    prev_x, prev_y = curr_x, curr_y
                except pyautogui.FailSafeException:
                    self.update_status("FAILSAFE ABORT! Mouse moved to corner. Tracking paused.")
                    time.sleep(2)
                
                # 2. BLINK DETECTION (Left & Right Eyes)
                left_ear = get_ear(LEFT_EYE, landmarks)
                right_ear = get_ear(RIGHT_EYE, landmarks)
                avg_ear = (left_ear + right_ear) / 2.0
                
                if blink_cooldown > 0:
                    blink_cooldown -= 1
                    
                if avg_ear < blink_threshold:
                    blink_frames += 1
                else:
                    # If eyes were closed for a few frames, trigger click
                    if blink_frames >= 2 and blink_cooldown == 0:
                        try:
                            pyautogui.click()
                            print("BLINK DETECTED - CLICK TRIGGERED")
                            self.update_status("Blink Click Executed!")
                            blink_cooldown = 15 # Wait before next click
                        except Exception:
                            pass
                    blink_frames = 0
            else:
                pass # Face not detected
                
            time.sleep(0.02) # Prevent max CPU usage
            
        cap.release()

    # ==========================================
    # THREAD 2: VOICE ASSISTANT CONTROL
    # ==========================================
    def voice_control_loop(self):
        global is_running, current_mode
        recognizer = sr.Recognizer()
        mic = sr.Microphone()
        
        with mic as source:
            recognizer.adjust_for_ambient_noise(source, duration=2)
            
        while is_running:
            if current_mode not in ["voice", "smart"]:
                time.sleep(0.5)
                continue
                
            self.update_status("Listening...")
            try:
                with mic as source:
                    audio = recognizer.listen(source, timeout=3, phrase_time_limit=8)
                    
                self.update_status("Processing Voice...")
                text = recognizer.recognize_google(audio).lower()
                print(f"[Voice Input]: {text}")
                
                # UI Control Commands
                if "voice mode" in text or "click voice mode" in text:
                    self.root.after(0, lambda: self.btn_voice.invoke())
                elif "face mode" in text or "click face mode" in text:
                    self.root.after(0, lambda: self.btn_face.invoke())
                elif "smart mode" in text or "start smart mode" in text:
                    self.root.after(0, lambda: self.btn_smart.invoke())
                elif "exit" in text or "shutdown" in text or "close" in text:
                    self.root.after(0, lambda: self.btn_exit.invoke())
                    break
                else:
                    # General AI Assistant Prompt
                    self.update_status(f"Thinking about: '{text}'...")
                    response = get_ai_response(text)
                    speak(response, self.update_status)
                    
            except sr.WaitTimeoutError:
                continue # Normal timeout, loop again
            except sr.UnknownValueError:
                self.update_status("Didn't catch that, listening again...")
            except Exception as e:
                time.sleep(1) # Prevent spamming network errors

if __name__ == "__main__":
    root = tk.Tk()
    app = LocomotiveApp(root)
    root.mainloop()
