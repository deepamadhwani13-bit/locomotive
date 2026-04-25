# AI Voice Assistant

This is a Python-based AI Voice Assistant that listens to your voice, sends your question to an AI API (OpenAI GPT), and reads the AI's response aloud.

## How It Works
1. **You Speak**: The script activates your microphone and uses Google Speech Recognition to convert your voice to text.
2. **AI Processing**: It sends your question to the OpenAI API.
3. **AI Speaks**: It converts the text response back to voice and prints it on the screen.
4. **Ends**: The program gracefully exits after one complete interaction so it doesn't leave your microphone running continuously.

---

## 1. Installation Steps

### Prerequisites
- Python 3.8+ installed on your computer.
- A working microphone.

### Setup
1. Open your terminal/command prompt and navigate to this folder.
2. Install the required Python libraries by running:
   ```bash
   pip install -r requirements.txt
   ```

---

## 2. API Setup (Google Gemini)

This project uses the Google Gemini API to generate intelligent answers for FREE.

1. Go to [Google AI Studio](https://aistudio.google.com/app/apikey).
2. Sign in with your Google account.
3. Click on "Create API key" and copy your new key.
4. Open `ai_assistant.py` in a text editor.
5. Find the line at the top:
   ```python
   GEMINI_API_KEY = "YOUR_GEMINI_API_KEY"
   ```
6. Replace `"YOUR_GEMINI_API_KEY"` with your actual key:
   ```python
   GEMINI_API_KEY = "AIzaSy..."
   ```

*(Note: Never share your API key publicly or upload it to GitHub).*

---

## 3. How to Run

Simply execute the script in your terminal:
```bash
python ai_assistant.py
```
- Wait for it to say `Adjusting for ambient noise...`
- When it says `Listening now!`, ask your question clearly into the microphone.
- To cancel, you can say "stop", "exit", or "quit".

---

## 4. Common Error Fixes

### Error: `AttributeError: Could not find PyAudio...` or `Failed to build PyAudio`
**Cause:** PyAudio needs C++ build tools or specific binaries on Windows.
**Fix (Windows):**
Instead of `pip install pyaudio`, use Christoph Gohlke’s binaries or run:
```bash
pip install pipwin
pipwin install pyaudio
```

### Error: `No module named 'openai'`
**Cause:** The OpenAI library is not installed correctly.
**Fix:** 
Run:
```bash
pip install openai --upgrade
```

### Error: `AuthenticationError` from OpenAI
**Cause:** Your API key is invalid or missing.
**Fix:** Double-check that you replaced `YOUR_API_KEY` in the script with a valid, active key from your OpenAI account. Ensure you have credits/billing enabled on your OpenAI account.

### Error: `TimeoutError` or "No speech detected"
**Cause:** The microphone didn't pick up audio within 5 seconds.
**Fix:** Ensure your default microphone is configured correctly in your OS settings and isn't muted. Speak louder and clearly.
