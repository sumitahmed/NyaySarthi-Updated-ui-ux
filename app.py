from flask import Flask, request, jsonify, render_template
from flask_cors import CORS
import os
import json
import logging
from dotenv import load_dotenv
from groq import Groq

# Load environment variables
load_dotenv()

# Configure logging
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')

# Initialize Flask app
app = Flask(__name__)
CORS(app)

# Configure Groq
GROQ_API_KEY = "your_api_key_here"  # Replace with your Groq API key
client = Groq(api_key=GROQ_API_KEY)

# File to store conversation history
CONVERSATION_HISTORY_FILE = "conversation_history.json"

# System prompt for legal assistant
SYSTEM_PROMPT = """You are NyayaSarthi, an AI legal assistant specializing in Indian law. 
You provide accurate, helpful information about Indian legal procedures, rights, and laws.
Be professional, clear, and cite relevant laws when possible. If you're unsure, advise consulting a lawyer.
Keep responses concise and informative."""

def load_conversation_history():
    """Load conversation history from file"""
    if os.path.exists(CONVERSATION_HISTORY_FILE):
        try:
            with open(CONVERSATION_HISTORY_FILE, 'r', encoding='utf-8') as f:
                return json.load(f)
        except json.JSONDecodeError:
            logging.warning("Conversation history file is corrupted. Starting fresh.")
            return []
    return []

def save_conversation_history(history):
    """Save conversation history to file"""
    try:
        with open(CONVERSATION_HISTORY_FILE, 'w', encoding='utf-8') as f:
            json.dump(history, f, ensure_ascii=False, indent=2)
        logging.info("Conversation history saved successfully.")
    except Exception as e:
        logging.error(f"Failed to save conversation history: {e}")

# Load existing conversation history
conversation_history = load_conversation_history()
logging.info("Conversation history loaded successfully.")

@app.route('/')
def index():
    """Serve the main page"""
    return render_template('index.html')

@app.route('/chat', methods=['POST'])
def chat():
    """Handle chat requests"""
    try:
        data = request.get_json()
        user_message = data.get('message', '').strip()
        language = data.get('language', 'en')

        if not user_message:
            return jsonify({'error': 'Message is required'}), 400

        # Build conversation context
        messages = [{"role": "system", "content": SYSTEM_PROMPT}]
        
        # Add recent conversation history (last 5 exchanges)
        recent_history = conversation_history[-10:] if len(conversation_history) > 10 else conversation_history
        for entry in recent_history:
            messages.append({"role": "user", "content": entry['user']})
            messages.append({"role": "assistant", "content": entry['ai']})
        
        messages.append({"role": "user", "content": user_message})

        # Generate response using Groq
        chat_completion = client.chat.completions.create(
            messages=messages,
            model="llama-3.1-70b-versatile",  # Fast and good model
            temperature=0.7,
            max_tokens=1024,
        )
        
        ai_response = chat_completion.choices[0].message.content.strip()

        # Save to conversation history
        conversation_history.append({
            'user': user_message,
            'ai': ai_response,
            'language': language
        })
        save_conversation_history(conversation_history)

        logging.info(f"User Input: {user_message} | AI Response: {ai_response}")

        return jsonify({'response': ai_response})

    except Exception as e:
        logging.error(f"Error in chat endpoint: {e}")
        return jsonify({
            'response': "I'm having trouble connecting. Please try again."
        }), 500

@app.route('/history')
def history():
    """Serve conversation history page"""
    return render_template('history.html')

@app.route('/api/history', methods=['GET'])
def get_history():
    """Get conversation history"""
    return jsonify(conversation_history)

if __name__ == '__main__':
    app.run(host='127.0.0.1', port=8000, debug=True)
