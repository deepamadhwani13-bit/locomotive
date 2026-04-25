import speech_recognition as sr
import pyttsx3
import pyautogui
import os
import threading

class VoiceController:
    def __init__(self):
        # Initialize text-to-speech engine
        self.engine = pyttsx3.init()
        self.engine.setProperty('rate', 150) # Speed of speech
        
        # Initialize speech recognizer
        self.recognizer = sr.Recognizer()
        
        # Adjust for ambient noise on start
        self.mic = sr.Microphone()
        with self.mic as source:
            print("Adjusting for ambient noise... Please wait.")
            self.recognizer.adjust_for_ambient_noise(source, duration=1)
            print("Adjustment complete.")
            
        self.is_running = True

    def speak(self, text):
        """Speak the given text."""
        print(f"System says: {text}")
        self.engine.say(text)
        self.engine.runAndWait()

    def listen_and_execute(self, stop_event):
        """Continuously listen for commands until stopped."""
        self.speak("Voice control activated. I am listening.")
        while self.is_running and not stop_event.is_set():
            try:
                with self.mic as source:
                    # Listen for a short phrase, timeout prevents hanging forever
                    audio = self.recognizer.listen(source, timeout=3, phrase_time_limit=5)
                
                command = self.recognizer.recognize_google(audio).lower()
                print(f"User said: {command}")
                
                # Process command
                self.process_command(command, stop_event)
                
            except sr.WaitTimeoutError:
                pass # Expected if no one speaks, just continue loop
            except sr.UnknownValueError:
                # Speech was unintelligible
                pass
            except sr.RequestError as e:
                print(f"Could not request results; {e}")
                
    def process_command(self, command, stop_event):
        """Parse and execute the voice command."""
        if "open notepad" in command:
            self.speak("Opening Notepad")
            os.system("notepad")
            
        elif "open chrome" in command:
            self.speak("Opening Google Chrome")
            # Windows command to start chrome
            os.system("start chrome")
            
        elif "type" in command:
            # Extract the text after "type"
            text_to_type = command.replace("type", "").strip()
            if text_to_type:
                self.speak(f"Typing: {text_to_type}")
                pyautogui.write(text_to_type)
            else:
                self.speak("What should I type?")
                
        elif "press enter" in command:
            pyautogui.press('enter')
            
        elif "stop" in command or "exit" in command:
            self.speak("Stopping the system. Goodbye.")
            self.is_running = False
            stop_event.set()
