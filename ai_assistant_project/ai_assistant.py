import speech_recognition as sr
import pyttsx3
import sys
import google.generativeai as genai

# -------------------------------------------------------------------
# Configuration
# -------------------------------------------------------------------
# Replace 'YOUR_GEMINI_API_KEY' with your actual Google Gemini API key.
# Get one for free at: https://aistudio.google.com/app/apikey
GEMINI_API_KEY = "AIzaSyA5fZwqauZ-TiqYsGc3vefWmNTFCZJk400"

def speak(text):
    """
    Converts the provided text into speech and prints it to the console.
    """
    print(f"\n[AI Assistant]: {text}")
    
    try:
        # Initialize the pyttsx3 TTS engine
        engine = pyttsx3.init()
        # Set speech rate
        engine.setProperty('rate', 160)
        # Speak the text
        engine.say(text)
        engine.runAndWait()
    except Exception as e:
        print(f"[Error in Text-to-Speech]: {e}")

def listen():
    """
    Listens to the microphone and uses Google Speech Recognition to convert it to text.
    Returns the recognized text as a string.
    """
    recognizer = sr.Recognizer()
    
    with sr.Microphone() as source:
        print("\n[System]: Adjusting for ambient noise... please wait.")
        recognizer.adjust_for_ambient_noise(source, duration=1)
        
        print("[System]: Listening now! Please ask your question...")
        # Play a simple sound or just rely on the print
        try:
            # Listen for user input with a timeout so it doesn't hang forever
            audio = recognizer.listen(source, timeout=5, phrase_time_limit=15)
            print("[System]: Processing audio...")
            
            # Use Google's free speech recognition to get text
            text = recognizer.recognize_google(audio)
            print(f"\n[You]: {text}")
            return text
            
        except sr.WaitTimeoutError:
            print("\n[System]: No speech detected. Timeout reached.")
            return None
        except sr.UnknownValueError:
            print("\n[System]: Sorry, I did not understand the audio.")
            return None
        except sr.RequestError as e:
            print(f"\n[System]: Could not request results from Google Speech Recognition service; {e}")
            return None
        except Exception as e:
            print(f"\n[System]: An unexpected error occurred while listening: {e}")
            return None

def process_query(prompt):
    """
    Sends the user's prompt to the Gemini API and returns the AI's response.
    """
    try:
        # Configure the Gemini API client
        genai.configure(api_key=GEMINI_API_KEY)
        
        # Initialize the model (gemini-2.5-flash is extremely fast and heavily optimized for free use)
        model = genai.GenerativeModel(
            model_name='gemini-2.5-flash',
            system_instruction="You are a helpful, concise AI voice assistant. Keep your answers brief and conversational, suitable for speech output."
        )
        
        # Call the API
        response = model.generate_content(prompt)
        
        # Extract the text content from the API response
        answer = response.text.strip()
        return answer
        
    except Exception as e:
        print(f"\n[AI Error]: Failed to get a response from Gemini: {e}")
        return "Sorry, I am having trouble connecting to my brain right now."

def main():
    """
    Main orchestration loop. Runs exactly once and stops.
    """
    print("="*50)
    print("      Welcome to the AI Voice Assistant")
    print("="*50)
    
    # 1. Capture user's voice input
    user_input = listen()
    
    # Check if we successfully got input, if not ask to repeat
    while not user_input:
        speak("I couldn't hear you properly. Please repeat.")
        user_input = listen()
        
    # Check for exit commands
    user_input_lower = user_input.lower()
    if "stop" in user_input_lower or "exit" in user_input_lower or "quit" in user_input_lower:
        speak("Goodbye!")
        sys.exit(0)
        
    # 2. Get AI response
    speak("Thinking...")
    ai_response = process_query(user_input)
    
    # 3. Speak the AI response
    speak(ai_response)
    
    print("\n[System]: Interaction complete. Program shutting down.")

if __name__ == "__main__":
    main()
