# ...existing code...
import os
import requests
import pyttsx3
import speech_recognition as sr
import datetime
from flask import Flask, render_template, request, jsonify


app = Flask(__name__, template_folder='templates')



# ---------------- Voice Engine ----------------
def speak(text: str):
    print("NEXUS:", text)
    engine = pyttsx3.init('sapi5')
    engine.setProperty('rate', 170)
    voices = engine.getProperty('voices')
    if voices:
        engine.setProperty('voice', voices[0].id)
    engine.say(text)
    engine.runAndWait()

# ---------------- Listen ----------------
def take_command(timeout: int = 6, phrase_time_limit: int = 8) -> str:
    r = sr.Recognizer()
    with sr.Microphone() as source:
        print("Listening...")
        r.pause_threshold = 0.8
        r.energy_threshold = 300
        try:
            audio = r.listen(source, timeout=timeout, phrase_time_limit=phrase_time_limit)
        except sr.WaitTimeoutError:
            return "None"
    try:
        print("Recognizing...")
        query = r.recognize_google(audio, language="en-in")
        print("You said:", query)
        return query.lower()
    except Exception:
        return "None"

# ---------------- GPT-4o API wrapper (via RapidAPI) ----------------
RAPIDAPI_KEY = os.getenv("RAPIDAPI_KEY", "6af84cfbbfmsh9eec418d4774ab3p1ad704jsn65007407d974")

def query_gpt4o(prompt: str) -> str:
    if not RAPIDAPI_KEY or RAPIDAPI_KEY.startswith("<PUT_YOUR"):
        return "RapidAPI key not set. Please set the RAPIDAPI_KEY environment variable."

    url = "https://chatgpt-42.p.rapidapi.com/gpt4"
    payload = {
        "messages": [{"role": "user", "content": prompt}],
        "web_access": False
    }
    headers = {
        'x-rapidapi-key': RAPIDAPI_KEY,
        'x-rapidapi-host': "chatgpt-42.p.rapidapi.com",
        'Content-Type': "application/json"
    }
    try:
        resp = requests.post(url, json=payload, headers=headers, timeout=30)
        resp.raise_for_status()
        data = resp.json()
        # The response from this API seems to be in the 'result' field
        cleaned_response = data.get("result", "I'm sorry, I couldn't get a proper response.").strip().replace('**', '').replace('##', '').replace('*', '').replace('#', '')
        return cleaned_response
    except Exception as e:
        print("API request error:", e)
        return f"Error contacting the API: {e}"

# ---------------- Greeting ----------------
def wish_me():
    hour = datetime.datetime.now().hour
    if 0 <= hour < 12:
        speak("Good morning.")
    elif 12 <= hour < 18:
        speak("Good afternoon.")
    else:
        speak("Good evening.")
    speak("I am Nexus. I'm ready. Talk to me.")
    
# ---------------- Flask Routes ----------------
@app.route('/')
def index():
    return render_template('index.html')

@app.route('/ask', methods=['POST'])
def ask():
    data = request.get_json()
    user_query = data.get('query')
    if not user_query:
        return jsonify({"Speak Something....."}), 400
    
    # send user speech text to GPT-4o and get the reply
    reply = query_gpt4o(user_query)
    return jsonify({"reply": reply})

# ---------------- Main execution ----------------
if __name__ == "__main__":
    app.run(debug=True, port=5000)