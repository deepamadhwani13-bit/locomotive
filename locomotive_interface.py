import cv2
import sys
import time
import pyttsx3
import speech_recognition as sr
import mediapipe as mp
import google.generativeai as genai

# ==========================================
# CONFIGURATION
# ==========================================
# IMPORTANT: Put your fresh Google Gemini API Key here!
GEMINI_API_KEY = "AIzaSyA5fZwqauZ-TiqYsGc3vefWmNTFCZJk400"
# Initialize MediaPipe Face Mesh
mp_face_mesh = mp.solutions.face_mesh
face_mesh = mp_face_mesh.FaceMesh(refine_landmarks=False, min_detection_confidence=0.5)

# ==========================================
# CORE MODULAR FUNCTIONS
# ==========================================

def speak(text):
    """
    Converts text to speech and provides clear voice feedback.
    """
    print(f"\n[System]: {text}")
    try:
        engine = pyttsx3.init()
        engine.setProperty('rate', 160)
        engine.say(text)
        engine.runAndWait()
    except Exception as e:
        print(f"[Error in Text-to-Speech]: {e}")

def listen():
    """
    Listens to microphone, handles errors securely, returns text.
    """
    recognizer = sr.Recognizer()
    with sr.Microphone() as source:
        print("\n[System]: Adjusting for ambient noise...")
        recognizer.adjust_for_ambient_noise(source, duration=1)
        
        speak("Listening...")
        try:
            audio = recognizer.listen(source, timeout=5, phrase_time_limit=10)
            print("[System]: Processing audio...")
            text = recognizer.recognize_google(audio)
            print(f"\n[You]: {text}")
            return text
            
        except sr.WaitTimeoutError:
            print("\n[System]: No speech detected.")
            return None
        except sr.UnknownValueError:
            print("\n[System]: Audio not understood.")
            return None
        except sr.RequestError as e:
            print(f"\n[System]: Network error with Speech Recognition; {e}")
            return None
        except Exception as e:
            print(f"\n[System]: Unexpected error: {e}")
            return None

def get_ai_response(prompt):
    """
    Sends text to Google Gemini AI and returns response safely.
    """
    try:
        genai.configure(api_key=GEMINI_API_KEY)
        model = genai.GenerativeModel(
            model_name='gemini-2.5-flash',
            system_instruction="You are a helpful, concise AI voice assistant. Keep your answers brief and conversational, suitable for speech output."
        )
        response = model.generate_content(prompt)
        return response.text.strip()
    except Exception as e:
        print(f"\n[AI Error]: {e}")
        return "Sorry, I am having trouble connecting to my brain right now. Please update your API key."

def detect_face():
    """
    Activates camera, waits for face, and closes immediately upon detection.
    """
    print("\n[Phase]: Activating camera to detect face...")
    cap = cv2.VideoCapture(0)
    
    if not cap.isOpened():
        print("Error: Could not open webcam.")
        return False
        
    print("Camera active. Waiting for face... (Press 'q' to quit)")
    face_detected = False
    
    while True:
        ret, frame = cap.read()
        if not ret:
            break
            
        frame = cv2.flip(frame, 1)
        rgb_frame = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
        
        results = face_mesh.process(rgb_frame)
        
        cv2.putText(frame, "Scanning for face...", (30, 40), cv2.FONT_HERSHEY_SIMPLEX, 0.8, (0, 255, 255), 2)
        cv2.putText(frame, "Press 'q' to quit", (30, 80), cv2.FONT_HERSHEY_SIMPLEX, 0.6, (0, 0, 255), 2)
        cv2.imshow("Face Recognition Scanner", frame)
        
        if results.multi_face_landmarks:
            print("\n[System]: Face detected!")
            face_detected = True
            
            # Show brief confirmation before closing safely
            cv2.putText(frame, "FACE DETECTED!", (30, 130), cv2.FONT_HERSHEY_SIMPLEX, 1.2, (0, 255, 0), 3)
            cv2.imshow("Face Recognition Scanner", frame)
            cv2.waitKey(1000)
            break
            
        # Clean safe exit loop
        if cv2.waitKey(1) & 0xFF == ord('q'):
            print("\n[System]: User aborted camera.")
            break
            
    # Always cleanup properly to avoid infinite background loops
    cap.release()
    cv2.destroyAllWindows()
    return face_detected


# ==========================================
# COMMON FLOW CONTROL
# ==========================================
def ask_to_continue():
    """
    Reusable voice prompt to handle while-loops safely.
    """
    speak("Do you want to continue? Say yes to continue, or no to exit.")
    ans = listen()
    
    if ans:
        ans_lower = ans.lower()
        if "no" in ans_lower or "exit" in ans_lower or "stop" in ans_lower or "shutdown" in ans_lower:
            speak("Terminating mode cleanly.")
            return False
        elif "yes" in ans_lower or "continue" in ans_lower:
            return True
        else:
            speak("I didn't catch a clear yes or no, assuming yes.")
            return True
    else:
        speak("No response. Terminating mode to be safe.")
        return False


# ==========================================
# PHASE 1: LOGIN SYSTEM
# ==========================================

def login_system():
    while True:
        print("\n" + "="*40)
        print("          MULTI-MODAL LOGIN SYSTEM")
        print("="*40)
        print("Please choose a login method:")
        print("1. Voice Login")
        print("2. Text Login")
        print("3. Face Login")
        print("4. Exit Program")
        
        speak("Welcome. Please choose a login method by typing 1, 2, 3, or 4.")
        choice = input("\nEnter choice (1-4): ").strip()
        
        if choice == '1':
            speak("Voice Login selected. Please say 'login' to authenticate.")
            voice_input = listen()
            if voice_input and "login" in voice_input.lower():
                speak("Voice recognized. Login successful!")
                return True
            else:
                speak("Voice login failed. Please try again.")
        
        elif choice == '2':
            speak("Text Login selected. Please type 'login' to authenticate.")
            text_input = input("Enter passcode: ").strip().lower()
            if text_input == "login":
                speak("Passcode accepted. Login successful!")
                return True
            else:
                speak("Incorrect passcode.")
                
        elif choice == '3':
            speak("Face Login selected. Looking for your face.")
            if detect_face():
                speak("Face recognized. Login successful!")
                return True
            else:
                speak("Face login aborted or failed.")
                
        elif choice == '4':
            speak("Exiting program. Goodbye!")
            sys.exit(0)
            
        else:
            speak("Invalid choice. Please select a valid option.")


# ==========================================
# PHASE 2: MAIN SYSTEM MODES
# ==========================================

def voice_assistant_mode():
    speak("Voice Assistant Mode activated.")
    running = True
    while running:
        user_input = listen()
        if not user_input:
            speak("I didn't hear anything. Let's try again.")
            continue
            
        if "exit" in user_input.lower() or "stop" in user_input.lower() or "shutdown" in user_input.lower():
            speak("Exiting Voice Assistant.")
            break
            
        speak("Processing...")
        ai_response = get_ai_response(user_input)
        speak(ai_response)
        
        running = ask_to_continue()

def face_recognition_mode():
    speak("Face Recognition Mode activated.")
    running = True
    while running:
        speak("Looking for your face.")
        if detect_face():
            speak("Status: Face detected successfully.")
        else:
            speak("Status: Face not detected or aborted.")
        
        running = ask_to_continue()

def text_input_mode():
    speak("Text Input Mode activated. Please use the keyboard.")
    running = True
    while running:
        user_input = input("\n[Type your question (or 'exit' to stop)]: ").strip()
        if user_input.lower() in ["exit", "stop", "shutdown"]:
            speak("Exiting Text Mode.")
            break
            
        print("\n[System]: Processing...")
        ai_response = get_ai_response(user_input)
        print(f"\n[AI]: {ai_response}")
        
        # Text mode uses text for continuation
        ans = input("\nDo you want to continue? (yes/no): ").strip().lower()
        if ans in ["no", "exit", "stop", "n"]:
            running = False
            speak("Exiting Text Mode.")

def smart_mode():
    speak("Smart Mode activated. I will wait for your face, then listen to your query.")
    running = True
    while running:
        speak("Looking for your face to activate system.")
        if not detect_face():
            speak("Activation aborted.")
            break
            
        speak("Face detected. I am listening to your query.")
        user_input = listen()
        if not user_input:
            speak("I didn't catch that. Aborting smart interaction.")
        else:
            if "exit" in user_input.lower() or "stop" in user_input.lower():
                speak("Exiting Smart Mode.")
                break
                
            speak("Processing your query...")
            ai_response = get_ai_response(user_input)
            speak(ai_response)
            
        running = ask_to_continue()


# ==========================================
# MAIN ORCHESTRATOR
# ==========================================

def main():
    print("="*60)
    print("Locomotive Disability Dexterity Interface")
    print("="*60)
    
    # 1. Login Phase
    if not login_system():
        sys.exit(0)
        
    # 2. Main Menu Phase
    while True:
        print("\n" + "="*40)
        print("          MAIN SYSTEM MENU")
        print("="*40)
        print("1. Voice Assistant")
        print("2. Face Recognition")
        print("3. Text Input")
        print("4. Smart Mode")
        print("5. Logout / Exit")
        
        speak("Main menu. Please type the number of the feature you want to use.")
        choice = input("\nEnter choice (1-5): ").strip()
        
        if choice == '1':
            voice_assistant_mode()
        elif choice == '2':
            face_recognition_mode()
        elif choice == '3':
            text_input_mode()
        elif choice == '4':
            smart_mode()
        elif choice == '5':
            speak("Logging out and shutting down. Goodbye!")
            sys.exit(0) # Exits cleanly without Ctrl+C
        else:
            speak("Invalid choice. Please try again.")

if __name__ == "__main__":
    main()
