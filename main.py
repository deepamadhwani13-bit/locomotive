import cv2
import threading
from face_control import process_frame
from voice_control import VoiceController

def main():
    print("Starting Locomotive Disability Dexterity Interface...")
    
    # Event to signal threads to stop
    stop_event = threading.Event()
    
    # Initialize voice controller
    vc = VoiceController()
    
    # Start voice listening in a separate thread so it doesn't block the video stream
    voice_thread = threading.Thread(target=vc.listen_and_execute, args=(stop_event,), daemon=True)
    voice_thread.start()
    
    # Initialize webcam
    cap = cv2.VideoCapture(0)
    if not cap.isOpened():
        print("Error: Could not open webcam.")
        stop_event.set()
        return

    print("Camera initialized. Press 'q' to quit.")
    
    try:
        # Main video loop
        while not stop_event.is_set():
            ret, frame = cap.read()
            if not ret:
                print("Error: Failed to grab frame.")
                break
                
            # Process the frame for face tracking and blinks
            processed_frame = process_frame(frame)
            
            # Display the resulting frame
            cv2.imshow("Dexterity Interface", processed_frame)
            
            # Check for 'q' key to stop manually
            if cv2.waitKey(1) & 0xFF == ord('q'):
                print("Manual exit requested.")
                vc.speak("Manual exit requested. Shutting down.")
                stop_event.set()
                break
                
    except KeyboardInterrupt:
        print("Interrupted by user.")
        stop_event.set()
        
    finally:
        # Cleanup
        print("Cleaning up resources...")
        cap.release()
        cv2.destroyAllWindows()
        vc.is_running = False
        print("Application closed.")

if __name__ == "__main__":
    main()
