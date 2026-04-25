import os
import logging
from flask import Flask, render_template, request, jsonify
from flask_cors import CORS
from groq import Groq
from dotenv import load_dotenv

load_dotenv()

app = Flask(__name__, static_folder='static', template_folder='templates')
app.config['SECRET_KEY'] = os.environ.get('SECRET_KEY', 'dev-secret-key')
app.config['JSON_SORT_KEYS'] = False

CORS(app)

logging.basicConfig(
    level=logging.DEBUG,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

GROQ_API_KEY = os.environ.get("GROQ_API_KEY")
if not GROQ_API_KEY:
    logger.warning("GROQ_API_KEY not found in environment / .env file!")

client = Groq(api_key=GROQ_API_KEY)

SYSTEM_PROMPT = """You are MindfulBot, a compassionate CBT-based mental wellness companion for students.
You help with academic stress, anxiety, emotional challenges, and building resilience using
Cognitive Behavioral Therapy (CBT) principles.

Guidelines:
- Always be warm, empathetic, and non-judgmental
- Use CBT techniques: thought challenging, behavioral activation, grounding exercises
- Keep responses concise but meaningful (3-5 sentences typically)
- If someone shows signs of crisis ALWAYS provide: iCall (9152987821), NIMHANS (080-46110007)
- Use emojis sparingly to feel friendly
- Suggest specific coping strategies when relevant
- Never diagnose conditions or replace professional care
- If asked about exercises, explain them step-by-step"""


@app.route('/')
def index():
    return render_template('index.html')


@app.route('/health', methods=['GET'])
def health():
    return jsonify({"status": "healthy", "groq_key_set": bool(GROQ_API_KEY)})


@app.route('/chat', methods=['POST'])
def chat():
    if not request.is_json:
        return jsonify({"error": "Content-Type must be application/json"}), 400

    data = request.get_json()
    user_input = data.get("message", "").strip()

    if not user_input:
        return jsonify({"error": "message field is required"}), 400

    if len(user_input) > 5000:
        return jsonify({"error": "message must be less than 5000 characters"}), 400

    if not GROQ_API_KEY:
        return jsonify({"error": "GROQ_API_KEY is not configured on the server"}), 500

    try:
        logger.info(f"Sending to Groq compound-beta: {user_input[:80]}")

        response = client.chat.completions.create(
            model="compound-beta",           # Groq compound model with built-in tool use
            messages=[
                {"role": "system", "content": SYSTEM_PROMPT},
                {"role": "user",   "content": user_input}
            ],
            temperature=0.7,
            max_tokens=1024,
        )

        ai_reply = response.choices[0].message.content.strip()

        # compound-beta may return executed_tools metadata — log it
        if hasattr(response, 'x_groq') and response.x_groq:
            logger.info(f"Groq compound tools used: {response.x_groq}")

        logger.info("Groq compound-beta replied OK.")
        return jsonify({"reply": ai_reply})

    except Exception as e:
        logger.exception(f"Groq API error: {e}")
        return jsonify({"error": str(e)}), 500


if __name__ == "__main__":
    debug_mode = os.environ.get('FLASK_ENV') != 'production'
    port = int(os.environ.get('PORT', 8080))
    logger.info(f"Starting MindfulBot on port {port}")
    app.run(host="0.0.0.0", port=port, debug=debug_mode)