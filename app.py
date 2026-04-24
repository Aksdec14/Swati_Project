import os
import logging
from flask import Flask, render_template, request, jsonify
from flask_cors import CORS
from openai import OpenAI
from dotenv import load_dotenv

load_dotenv()

app = Flask(__name__, static_folder='static', template_folder='templates')
app.config['SECRET_KEY'] = os.environ.get('SECRET_KEY', 'dev-secret-key')
app.config['JSON_SORT_KEYS'] = False

CORS(app)

logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

client = OpenAI(
    api_key=os.environ.get("OPENAI_API_KEY"),
    base_url="https://api.groq.com/openai/v1",
)


@app.route('/')
def index():
    return render_template('index.html')


@app.route('/health', methods=['GET'])
def health():
    return jsonify({"status": "healthy"})


@app.route('/chat', methods=['POST'])
def chat():
    if not request.is_json:
        return jsonify({"error": "Content-Type must be application/json"}), 400
    
    data = request.get_json()
    user_input = data.get("message")
    
    if not user_input:
        return jsonify({"error": "message field is required"}), 400
    
    if not isinstance(user_input, str) or len(user_input.strip()) == 0:
        return jsonify({"error": "message must be a non-empty string"}), 400
    
    if len(user_input) > 5000:
        return jsonify({"error": "message must be less than 5000 characters"}), 400

    prompt = f"""
You are an AI Mental Health Support Chatbot designed to assist students 
with stress, anxiety, and motivation. Use principles of Cognitive Behavioral Therapy (CBT)
to provide calm, empathetic, and supportive replies.

User: {user_input}
AI:
"""

    try:
        response = client.responses.create(
            model="openai/gpt-oss-20b",
            input=prompt,
        )
        ai_reply = response.output_text.strip()
        return jsonify({"reply": ai_reply})
    except Exception as e:
        logger.error(f"Chat error: {str(e)}")
        return jsonify({"error": "Failed to get response from AI service"}), 500


if __name__ == "__main__":
    debug_mode = os.environ.get('FLASK_ENV') != 'production'
    app.run(host="0.0.0.0", port=8080, debug=debug_mode)