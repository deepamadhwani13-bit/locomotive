import cv2
import sys
import time

# Import Face tracking resources
from face_control import face_mesh

# Import AI Assistant resources
from ai_assistant_project.ai_assistant import listen, process_query, speak

def wait_for_face():
    """
    Phase 1: Turns on the camera and waits until a face is detected.
    Returns True if face is found, False if user quits (presses 'q').
    """
    print("\n[Phase 1]: Waking up camera...")
    cap = cv2.VideoCapture(0)
    
    if not cap.isOpened():
        print("Error: Could not open webcam.")
        return False
        
    print("Camera active. Looking for a face to start... (Press 'q' to quit safely)")
    
    face_detected = False
    
    while True:
        ret, frame = cap.read()
        if not ret:
            print("Error reading from camera.")
            break
            
        # Flip the frame horizontally for a selfie-view display
        frame = cv2.flip(frame, 1)
        rgb_frame = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
        
        # Process the frame to find a face
        results = face_mesh.process(rgb_frame)
        
        # Draw some text to show it's scanning
        cv2.putText(frame, "Scanning for face...", (50, 50), cv2.FONT_HERSHEY_SIMPLEX, 1, (0, 255, 255), 2)
        cv2.putText(frame, "Press 'q' to quit", (50, 100), cv2.FONT_HERSHEY_SIMPLEX, 0.7, (0, 0, 255), 2)
        
        cv2.imshow("Wake on Face Scanner", frame)
        
        # Check if a face is in the frame
        if results.multi_face_landmarks:
            print("\n[System]: Face detected! Waking up AI Assistant...")
            face_detected = True
            
            # Show a green confirmation text briefly before closing
            cv2.putText(frame, "FACE DETECTED!", (50, 150), cv2.FONT_HERSHEY_SIMPLEX, 1.5, (0, 255, 0), 3)
            cv2.imshow("Wake on Face Scanner", frame)
            cv2.waitKey(1000) # Pause for 1 second to let user see it found them
            break
            
        # Check for 'q' to quit safely
        if cv2.waitKey(1) & 0xFF == ord('q'):
            print("\n[System]: User pressed 'q'. Quitting camera...")
            break
            
    # Clean exit of the camera, NO infinite loops left over
    cap.release()
    cv2.destroyAllWindows()
    
    return face_detected

def conversational_loop():
    """
    Phase 2: The conversational AI loop.
    Asks the user a question, gets response from Gemini, and asks to continue.
    Properly utilizes a running = True state variable.
    """
    running = True
    speak("Hello! I am awake. How can I help you today?")
    
    while running:
        # 1. Listen for user query
        user_input = listen()
        
        if not user_input:
            speak("I didn't catch that. Let's try again.")
            continue
            
        # Safe exit via voice during the query phase
        ans_lower = user_input.lower()
        if "exit" in ans_lower or "stop" in ans_lower or "quit" in ans_lower:
            speak("Goodbye!")
            running = False
            break
            
        # 2. Get AI Response
        speak("Thinking...")
        ai_response = process_query(user_input)
        speak(ai_response)
        
        # 3. Continuation prompt
        speak("Do you want to ask another question? Say yes, or say no to stop.")
        
        # Wait for "yes" or "no"
        continue_response = listen()
        if continue_response:
            ans = continue_response.lower()
            if "no" in ans or "stop" in ans or "exit" in ans or "quit" in ans:
                speak("Alright, shutting down. Goodbye!")
                running = False
            elif "yes" in ans or "continue" in ans:
                speak("Okay, what is your next question?")
                # the loop restarts naturally
            else:
                speak("I didn't hear a clear yes or no, so I will assume we are continuing!")
        else:
            speak("No response heard. Shutting down. Goodbye!")
            running = False

def main():
    print("="*50)
    print("      Unified AI Accessibility Interface")
    print("="*50)
    
    # Run Phase 1: Wait for Face
    found_face = wait_for_face()
    
    # Run Phase 2: If face was found, start Conversational AI
    if found_face:
        conversational_loop()
    else:
        print("\n[System]: Application closed safely.")

if __name__ == "__main__":
    main()
