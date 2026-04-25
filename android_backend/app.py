from flask import Flask, request, jsonify
import google.generativeai as genai

app = Flask(__name__)

# ==========================================
# CONFIGURATION
# ==========================================
# IMPORTANT: Put your fresh Google Gemini API Key here!
GEMINI_API_KEY = "AIzaSyA5fZwqauZ-TiqYsGc3vefWmNTFCZJk400"
genai.configure(api_key=GEMINI_API_KEY)

model = genai.GenerativeModel(
    model_name='gemini-2.5-flash',
    system_instruction="You are a helpful, concise AI voice assistant. Keep your answers brief and conversational, suitable for speech output."
)

@app.route('/api/chat', methods=['POST'])
def chat():
    """
    Receives JSON: {"prompt": "User query here"}
    Returns JSON: {"response": "AI answer here"}
    """
    try:
        data = request.get_json()
        prompt = data.get('prompt', '')
        
        if not prompt:
            return jsonify({"error": "No prompt provided"}), 400
            
        # Send prompt to Gemini API
        response = model.generate_content(prompt)
        answer = response.text.strip()
        
        return jsonify({"response": answer})
        
    except Exception as e:
        print(f"\n[AI Error]: {e}")
        return jsonify({"response": "Sorry, I am having trouble connecting to my brain right now."})

if __name__ == '__main__':
    # Run on all network interfaces so Android phone can reach it
    app.run(host='0.0.0.0', port=5000, debug=True)
