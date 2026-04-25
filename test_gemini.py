import google.generativeai as genai
import sys

try:
    genai.configure(api_key="AIzaSyA5fZwqauZ-TiqYsGc3vefWmNTFCZJk400")
    model = genai.GenerativeModel('gemini-2.5-flash')
    response = model.generate_content("hello")
    print("SUCCESS:", response.text)
except Exception as e:
    print("ERROR:", e)
