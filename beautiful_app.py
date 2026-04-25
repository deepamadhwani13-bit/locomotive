import cv2
import time
import math
import pyttsx3
import threading
import pyautogui
import customtkinter as ctk
import mediapipe as mp
import speech_recognition as sr
import openai

# ==========================================
# CONFIGURATION & INITIALIZATION
# ==========================================
pyautogui.FAILSAFE = True
screen_w, screen_h = pyautogui.size()

# OpenRouter Setup
# ==========================================
# PASTE YOUR NEW API KEY BELOW:
# ==========================================
OPENROUTER_API_KEY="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"
client = openai.OpenAI(
    base_url="https://openrouter.ai/api/v1",
    api_key=OPENROUTER_API_KEY
)

# MediaPipe Setup
mp_face_mesh = mp.solutions.face_mesh
face_mesh = mp_face_mesh.FaceMesh(refine_landmarks=True, min_detection_confidence=0.5, min_tracking_confidence=0.5)

# Globals
current_mode = "face_voice" # Default to face+voice so tracking works immediately
is_running = True
app_state = "intro" # intro, login, auth_voice, auth_face, auth_text, main

# Eye Landmarks for Blink Detection
LEFT_EYE = [362, 385, 387, 263, 373, 380]
RIGHT_EYE = [33, 160, 158, 133, 153, 144]

# ==========================================
# HELPER FUNCTIONS (From main.py / face_control)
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
        response = client.chat.completions.create(
            model="openrouter/free", # Guaranteed free model auto-selected by OpenRouter
            messages=[{"role": "user", "content": prompt}],
            extra_headers={
                "HTTP-Referer": "http://localhost",
                "X-Title": "Locomotive AI"
            }
        )
        return response.choices[0].message.content.strip()
    except Exception as e:
        print(f"AI Error: {e}")
        return f"API Connection Error: {str(e)}"

def get_distance(p1, p2):
    return math.hypot(p1.x - p2.x, p1.y - p2.y)

def get_ear(landmarks, eye_indices):
    v1 = get_distance(landmarks[eye_indices[1]], landmarks[eye_indices[5]])
    v2 = get_distance(landmarks[eye_indices[2]], landmarks[eye_indices[4]])
    h = get_distance(landmarks[eye_indices[0]], landmarks[eye_indices[3]])
    if h == 0: return 0
    return (v1 + v2) / (2.0 * h)

# ==========================================
# BEAUTIFUL UI CLASS
# ==========================================
ctk.set_appearance_mode("Dark")  # Modes: "System" (standard), "Dark", "Light"
ctk.set_default_color_theme("blue")  # Themes: "blue" (standard), "green", "dark-blue"

class LocomotiveBeautifulApp(ctk.CTk):
    def __init__(self):
        super().__init__()
        
        self.title("Locomotive AI Interface")
        self.geometry("900x650")
        self.resizable(False, False)
        
        # UI State Variables
        self.chat_history = []
        
        # Create Container
        self.container = ctk.CTkFrame(self)
        self.container.pack(fill="both", expand=True)
        
        # Start background threads
        self.start_threads()
        
        # Load Intro Page First
        self.show_intro_page()

    # ==========================================
    # INTRO PAGE
    # ==========================================
    def show_intro_page(self):
        global app_state
        app_state = "intro"
        for widget in self.container.winfo_children():
            widget.destroy()
            
        self.intro_frame = ctk.CTkFrame(self.container, fg_color="#0f172a", corner_radius=0)
        self.intro_frame.pack(fill="both", expand=True)
        
        # Title with primary color
        title = ctk.CTkLabel(self.intro_frame, text="🚂 LOCOMOTIVE", font=ctk.CTkFont(family="Helvetica", size=55, weight="bold"), text_color="#3b82f6")
        title.place(relx=0.5, rely=0.4, anchor="center")
        
        subtitle = ctk.CTkLabel(self.intro_frame, text="Empowering Accessibility & Independence", font=ctk.CTkFont(size=22), text_color="#94a3b8")
        subtitle.place(relx=0.5, rely=0.5, anchor="center")
        
        threading.Thread(target=lambda: speak("Welcome to Locomotive. Initializing system."), daemon=True).start()
        
        # Transition after 3.5 seconds
        self.after(3500, self.show_login_page)

    # ==========================================
    # LOGIN PAGE
    # ==========================================
    def show_login_page(self):
        global app_state
        app_state = "login"
        for widget in self.container.winfo_children():
            widget.destroy()
            
        self.login_frame = ctk.CTkFrame(self.container, width=500, height=500, corner_radius=20, fg_color="#1e293b", border_width=2, border_color="#334155")
        self.login_frame.place(relx=0.5, rely=0.5, anchor="center")
        
        title = ctk.CTkLabel(self.login_frame, text="Sign In", font=ctk.CTkFont(size=36, weight="bold"), text_color="white")
        title.pack(pady=(40, 10))
        
        subtitle = ctk.CTkLabel(self.login_frame, text="Select your preferred method by clicking or speaking", font=ctk.CTkFont(size=16), text_color="#94a3b8")
        subtitle.pack(pady=(0, 40))
        
        self.btn_login_voice = ctk.CTkButton(self.login_frame, text="🎤 Voice Login", height=60, fg_color="#16a34a", hover_color="#15803d", font=ctk.CTkFont(size=20, weight="bold"), command=self.show_auth_voice_page)
        self.btn_login_voice.pack(fill="x", padx=50, pady=12)
        
        self.btn_login_face = ctk.CTkButton(self.login_frame, text="👁️ Face Scan Login", height=60, fg_color="#2563eb", hover_color="#1d4ed8", font=ctk.CTkFont(size=20, weight="bold"), command=self.show_auth_face_page)
        self.btn_login_face.pack(fill="x", padx=50, pady=12)
        
        self.btn_login_text = ctk.CTkButton(self.login_frame, text="⌨️ Text Password", height=60, fg_color="#7c3aed", hover_color="#6d28d9", font=ctk.CTkFont(size=20, weight="bold"), command=self.show_auth_text_page)
        self.btn_login_text.pack(fill="x", padx=50, pady=12)
        
        threading.Thread(target=lambda: speak("Please select an authentication method."), daemon=True).start()

    # ==========================================
    # AUTHENTICATION PAGES
    # ==========================================
    def show_auth_voice_page(self):
        global app_state
        app_state = "auth_voice"
        for widget in self.container.winfo_children():
            widget.destroy()
            
        frame = ctk.CTkFrame(self.container, width=500, height=450, corner_radius=20, fg_color="#1e293b", border_width=2, border_color="#16a34a")
        frame.place(relx=0.5, rely=0.5, anchor="center")
        
        title = ctk.CTkLabel(frame, text="🎤 Voice Authentication", font=ctk.CTkFont(size=28, weight="bold"), text_color="#22c55e")
        title.pack(pady=(50, 20))
        
        lbl = ctk.CTkLabel(frame, text="Please speak the passphrase:\n\n'Locomotive Login'", font=ctk.CTkFont(size=20), text_color="white")
        lbl.pack(pady=30)
        
        btn_back = ctk.CTkButton(frame, text="Back", height=45, fg_color="#475569", hover_color="#334155", font=ctk.CTkFont(size=16, weight="bold"), command=self.show_login_page)
        btn_back.pack(pady=(50, 0))
        
        threading.Thread(target=lambda: speak("Please speak the passphrase: Locomotive Login"), daemon=True).start()

    def show_auth_face_page(self):
        global app_state
        app_state = "auth_face"
        for widget in self.container.winfo_children():
            widget.destroy()
            
        frame = ctk.CTkFrame(self.container, width=500, height=450, corner_radius=20, fg_color="#1e293b", border_width=2, border_color="#2563eb")
        frame.place(relx=0.5, rely=0.5, anchor="center")
        
        title = ctk.CTkLabel(frame, text="👁️ Face Authentication", font=ctk.CTkFont(size=28, weight="bold"), text_color="#3b82f6")
        title.pack(pady=(50, 20))
        
        lbl = ctk.CTkLabel(frame, text="Use your nose to aim and blink to click.", font=ctk.CTkFont(size=18), text_color="#94a3b8")
        lbl.pack(pady=10)
        
        self.btn_auth_face = ctk.CTkButton(frame, text="Blink to Authenticate", height=70, width=300, fg_color="#2563eb", hover_color="#1d4ed8", font=ctk.CTkFont(size=22, weight="bold"), command=lambda: self.login_success("face"))
        self.btn_auth_face.pack(pady=40)
        
        btn_back = ctk.CTkButton(frame, text="Back", height=45, width=120, fg_color="#475569", hover_color="#334155", font=ctk.CTkFont(size=16, weight="bold"), command=self.show_login_page)
        btn_back.pack()
        
        threading.Thread(target=lambda: speak("Use your nose to hover and blink to click the authenticate button."), daemon=True).start()

    def show_auth_text_page(self):
        global app_state
        app_state = "auth_text"
        for widget in self.container.winfo_children():
            widget.destroy()
            
        frame = ctk.CTkFrame(self.container, width=500, height=450, corner_radius=20, fg_color="#1e293b", border_width=2, border_color="#7c3aed")
        frame.place(relx=0.5, rely=0.5, anchor="center")
        
        title = ctk.CTkLabel(frame, text="⌨️ Text Authentication", font=ctk.CTkFont(size=28, weight="bold"), text_color="#a855f7")
        title.pack(pady=(50, 20))
        
        self.pwd_entry = ctk.CTkEntry(frame, placeholder_text="Enter password (hint: 1234)", height=55, width=350, font=ctk.CTkFont(size=18), show="*")
        self.pwd_entry.pack(pady=30)
        
        btn_submit = ctk.CTkButton(frame, text="Submit", height=55, width=250, fg_color="#7c3aed", hover_color="#6d28d9", font=ctk.CTkFont(size=20, weight="bold"), command=self.check_text_auth)
        btn_submit.pack(pady=10)
        
        btn_back = ctk.CTkButton(frame, text="Back", height=45, width=120, fg_color="#475569", hover_color="#334155", font=ctk.CTkFont(size=16, weight="bold"), command=self.show_login_page)
        btn_back.pack(pady=10)
        
        threading.Thread(target=lambda: speak("Please enter your text password."), daemon=True).start()

    def check_text_auth(self):
        pwd = self.pwd_entry.get().strip()
        if pwd == "1234":
            self.login_success("text")
        else:
            threading.Thread(target=lambda: speak("Incorrect password"), daemon=True).start()

    def login_success(self, method="face_voice"):
        global app_state
        app_state = "main"
        if method == "face":
            method = "face_voice"
        self.show_main_page(method)
        threading.Thread(target=lambda: speak("Login successful. Welcome to the main dashboard.", self.update_chat_log), daemon=True).start()

    # ==========================================
    # MAIN PAGE
    # ==========================================
    def show_main_page(self, method="face_voice"):
        for widget in self.container.winfo_children():
            widget.destroy()
            
        self.sidebar = ctk.CTkFrame(self.container, width=240, corner_radius=0, fg_color="#0f172a")
        self.sidebar.pack(side="left", fill="y")
        
        logo = ctk.CTkLabel(self.sidebar, text="MODES", font=ctk.CTkFont(size=26, weight="bold"), text_color="white")
        logo.pack(pady=35)
        
        self.btn_voice = ctk.CTkButton(self.sidebar, text="🎤 Voice", height=55, fg_color="transparent", border_width=2, border_color="#22c55e", text_color="#22c55e", font=ctk.CTkFont(size=18, weight="bold"), command=lambda: self.set_mode("voice"))
        self.btn_voice.pack(fill="x", padx=20, pady=10)
        
        self.btn_face = ctk.CTkButton(self.sidebar, text="👁️+🎤 Face + Voice", height=55, fg_color="transparent", border_width=2, border_color="#3b82f6", text_color="#3b82f6", font=ctk.CTkFont(size=18, weight="bold"), command=lambda: self.set_mode("face_voice"))
        self.btn_face.pack(fill="x", padx=20, pady=10)
        
        self.btn_text = ctk.CTkButton(self.sidebar, text="⌨️ Text", height=55, fg_color="transparent", border_width=2, border_color="#8b5cf6", text_color="#8b5cf6", font=ctk.CTkFont(size=18, weight="bold"), command=lambda: self.set_mode("text"))
        self.btn_text.pack(fill="x", padx=20, pady=10)
        
        self.btn_exit = ctk.CTkButton(self.sidebar, text="❌ Exit", height=55, fg_color="#ef4444", hover_color="#dc2626", font=ctk.CTkFont(size=18, weight="bold"), command=self.exit_app)
        self.btn_exit.pack(fill="x", padx=20, side="bottom", pady=40)

        self.content = ctk.CTkFrame(self.container, fg_color="#1e293b", corner_radius=20)
        self.content.pack(side="right", fill="both", expand=True, padx=25, pady=25)
        
        self.current_mode_label = ctk.CTkLabel(self.content, text="Current Mode: FACE + VOICE", font=ctk.CTkFont(size=26, weight="bold"), text_color="#3b82f6")
        self.current_mode_label.pack(pady=25)
        
        self.textbox = ctk.CTkTextbox(self.content, font=ctk.CTkFont(size=18), corner_radius=15, fg_color="#0f172a", text_color="#e2e8f0", border_width=1, border_color="#334155")
        self.textbox.pack(fill="both", expand=True, padx=25, pady=(0, 25))
        self.textbox.insert("0.0", "System: Welcome! Please select a mode from the sidebar.\n\n")
        
        self.input_frame = ctk.CTkFrame(self.content, fg_color="transparent")
        self.input_frame.pack(fill="x", padx=25, pady=(0, 25))
        
        self.entry = ctk.CTkEntry(self.input_frame, placeholder_text="Type your message here...", height=60, font=ctk.CTkFont(size=18), corner_radius=12)
        self.entry.pack(side="left", fill="x", expand=True, padx=(0, 15))
        
        self.btn_send = ctk.CTkButton(self.input_frame, text="SEND", height=60, width=120, fg_color="#3b82f6", hover_color="#2563eb", font=ctk.CTkFont(size=18, weight="bold"), command=self.handle_text_input)
        self.btn_send.pack(side="right")
        
        self.set_mode(method)

    def update_chat_log(self, message):
        try:
            self.after(0, self._insert_log, message)
        except:
            pass
        
    def _insert_log(self, message):
        self.textbox.insert("end", message + "\n\n")
        self.textbox.see("end")

    def set_mode(self, mode):
        global current_mode
        current_mode = mode
        display_mode = "FACE + VOICE" if mode == "face_voice" else mode.upper()
        self.current_mode_label.configure(text=f"Current Mode: {display_mode}")
        self.update_chat_log(f"System: Switched to {display_mode} mode.")
        
        colors = {"voice": "#22c55e", "face_voice": "#3b82f6", "text": "#8b5cf6"}
        c_color = colors.get(mode, "white")
        self.current_mode_label.configure(text_color=c_color)
        
        self.btn_voice.configure(fg_color=colors["voice"] if mode=="voice" else "transparent")
        self.btn_face.configure(fg_color=colors["face_voice"] if mode=="face_voice" else "transparent")
        self.btn_text.configure(fg_color=colors["text"] if mode=="text" else "transparent")

    def handle_text_input(self):
        global current_mode
        if current_mode != "text":
            self.update_chat_log("System: Please switch to Text Mode first.")
            return
            
        text = self.entry.get().strip()
        if not text: return
        
        self.entry.delete(0, "end")
        self.update_chat_log(f"You: {text}")
        
        def process():
            response = get_ai_response(text)
            speak(response, self.update_chat_log)
        threading.Thread(target=process, daemon=True).start()

    def exit_app(self):
        global is_running
        is_running = False
        self.destroy()

    # ==========================================
    # THREADS
    # ==========================================
    def start_threads(self):
        threading.Thread(target=self.face_control_loop, daemon=True).start()
        threading.Thread(target=self.voice_control_loop, daemon=True).start()

    def face_control_loop(self):
        global is_running, current_mode, app_state
        cap = cv2.VideoCapture(0)
        
        prev_x, prev_y = screen_w // 2, screen_h // 2
        smooth_factor = 0.5 
        last_click_time = 0
        click_cooldown = 1.0
        
        while is_running:
            if app_state in ["intro", "auth_text"]:
                time.sleep(0.5)
                continue
            if app_state == "main" and current_mode != "face_voice":
                time.sleep(0.5)
                continue
                
            ret, frame = cap.read()
            if not ret:
                time.sleep(0.1)
                continue
                
            frame = cv2.flip(frame, 1)
            rgb_frame = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
            results = face_mesh.process(rgb_frame)
            
            if results.multi_face_landmarks:
                landmarks = results.multi_face_landmarks[0].landmark
                
                # Use exactly the math from locomotive_ui.py to prevent freezing
                nose = landmarks[4]
                target_x = int(nose.x * screen_w)
                target_y = int(nose.y * screen_h)
                
                curr_x = prev_x + (target_x - prev_x) * smooth_factor
                curr_y = prev_y + (target_y - prev_y) * smooth_factor
                
                try:
                    pyautogui.moveTo(curr_x, curr_y)
                    prev_x, prev_y = curr_x, curr_y
                except pyautogui.FailSafeException:
                    pass
                    
                left_ear = get_ear(landmarks, LEFT_EYE)
                right_ear = get_ear(landmarks, RIGHT_EYE)
                avg_ear = (left_ear + right_ear) / 2.0
                
                if avg_ear < 0.20:
                    current_time = time.time()
                    if current_time - last_click_time > click_cooldown:
                        try:
                            pyautogui.click()
                            if app_state == "main":
                                self.update_chat_log("System: Blink detected! Mouse clicked.")
                            last_click_time = current_time
                        except Exception:
                            pass
            
            time.sleep(0.02)
        cap.release()

    def voice_control_loop(self):
        global is_running, current_mode, app_state
        recognizer = sr.Recognizer()
        mic = sr.Microphone()
        
        with mic as source:
            recognizer.adjust_for_ambient_noise(source, duration=2)
            
        while is_running:
            if app_state == "intro":
                time.sleep(0.5)
                continue
                
            # Voice is active in BOTH 'voice' and 'face_voice' modes
            if app_state == "main" and current_mode not in ["voice", "face_voice"]:
                time.sleep(0.5)
                continue
                
            try:
                with mic as source:
                    audio = recognizer.listen(source, timeout=3, phrase_time_limit=8)
                    
                text = recognizer.recognize_google(audio).lower()
                print(f"[Voice in {app_state}]: {text}")
                
                if "exit" in text or "shutdown" in text:
                    self.after(0, self.exit_app)
                    break
                
                if app_state == "login":
                    if "voice" in text:
                        self.after(0, self.show_auth_voice_page)
                    elif "face" in text:
                        self.after(0, self.show_auth_face_page)
                    elif "text" in text:
                        self.after(0, self.show_auth_text_page)
                        
                elif app_state == "auth_voice":
                    if "locomotive login" in text:
                        self.after(0, lambda: self.login_success("voice"))
                    elif "back" in text:
                        self.after(0, self.show_login_page)
                        
                elif app_state == "main":
                    self.update_chat_log(f"You (Voice): {text}")
                    if "voice mode" in text:
                        self.after(0, lambda: self.btn_voice.invoke())
                    elif "face mode" in text or "voice feature" in text:
                        self.after(0, lambda: self.btn_face.invoke())
                    elif "text mode" in text:
                        self.after(0, lambda: self.btn_text.invoke())
                    else:
                        response = get_ai_response(text)
                        speak(response, self.update_chat_log)
                        
            except sr.WaitTimeoutError:
                continue
            except sr.UnknownValueError:
                pass
            except Exception as e:
                time.sleep(1)

if __name__ == "__main__":
    app = LocomotiveBeautifulApp()
    app.mainloop()
