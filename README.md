# 🩺 MediBot — AI Medical Chatbot

A professional AI-powered medical chatbot built with Python (Flask) and vanilla JavaScript. Designed for symptom analysis, first aid guidance, and health information delivery through a clean, responsive web interface.

---

## 📌 Features

| Feature | Description |
|---|---|
| **Symptom Analysis** | Detects symptoms from natural language and maps to possible conditions |
| **First Aid Guidance** | Step-by-step first aid instructions for 7+ emergency scenarios |
| **Health Information** | Medical FAQs covering BMI, blood pressure, blood sugar, and more |
| **Wellness Tips** | Curated health and lifestyle tips |
| **Emergency Detection** | Automatically detects emergency keywords and provides critical contacts |
| **Session Management** | Per-user conversation context tracking |
| **Responsive UI** | Works seamlessly on desktop, tablet, and mobile |

---

## 🛠️ Tech Stack

- **Backend:** Python 3.10+, Flask 3.0
- **Frontend:** HTML5, CSS3, Vanilla JavaScript (ES6+)
- **NLP:** Rule-based keyword extraction with regex pattern matching
- **Fonts & Icons:** Google Fonts (Inter), Font Awesome 6

---

## 📁 Project Structure

```
Medical Chatbot/
├── app.py                    # Flask application entry point
├── requirements.txt          # Python dependencies
├── chatbot/
│   ├── __init__.py
│   ├── engine.py             # Core NLP and conversation logic
│   └── knowledge_base.py     # Medical knowledge data (symptoms, FAQs, first aid)
├── templates/
│   └── index.html            # Main chat interface
└── static/
    ├── css/
    │   └── style.css         # Professional responsive stylesheet
    └── js/
        └── chat.js           # Frontend chat logic
```

---

## 🚀 Getting Started

### Prerequisites
- Python 3.10 or higher
- pip (Python package manager)

### Installation

```bash
# 1. Clone or navigate to the project directory
cd "Medical Chatbot"

# 2. Create a virtual environment (recommended)
python -m venv venv

# Activate on Windows
venv\Scripts\activate

# Activate on macOS/Linux
source venv/bin/activate

# 3. Install dependencies
pip install -r requirements.txt

# 4. Run the application
python app.py
```

### Access the Application
Open your browser and navigate to: **http://localhost:5000**

---

## 💬 Usage Examples

| User Input | Bot Response |
|---|---|
| `I have a fever and headache` | Symptom analysis with possible conditions and advice |
| `First aid for burns` | Step-by-step burn treatment instructions |
| `What is normal blood pressure?` | Medical reference values with context |
| `Give me a health tip` | Random wellness tip from curated database |
| `I'm having a heart attack` | Emergency alert with 911 and crisis contacts |

---

## 🔌 API Endpoints

| Method | Endpoint | Description |
|---|---|---|
| `GET` | `/` | Serve the chat interface |
| `POST` | `/api/chat` | Process user message, return bot response |
| `POST` | `/api/reset` | Reset conversation session |
| `GET` | `/api/health` | API health check |

### Sample API Request
```json
POST /api/chat
{
  "message": "I have a fever and sore throat"
}
```

### Sample API Response
```json
{
  "response": "**🟡 Symptom Analysis: Fever**\n\n...",
  "type": "symptom_analysis",
  "suggestions": ["I have other symptoms too", "When should I see a doctor?"],
  "timestamp": "10:30 AM"
}
```

---

## ⚠️ Disclaimer

This chatbot is designed for **educational and informational purposes only**. It does not provide medical diagnoses, prescriptions, or professional medical advice. Always consult a qualified healthcare professional for medical concerns.

---

## 👨‍💻 Author

**[Your Name]**  
B.Tech Computer Science | [Your College Name]  
[your.email@example.com] | [LinkedIn Profile]

---

## 📄 License

This project is open-source and available under the [MIT License](LICENSE).
