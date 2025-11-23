# 🎯 AI Interview Practice Partner

An **AI-powered interview simulation platform** that conducts realistic role-based mock interviews, adapts to different user personas, and provides structured feedback on performance — powered by **FastAPI**, **Streamlit**, and **Google Gemini 2.5 Flash**.

---

## 🚀 Features

- 🎙️ **Dynamic Interview Simulation**
  - Choose your role, experience level, and interview type.
  - AI asks one question at a time and gives contextual follow-ups.
  - Keeps tone short, professional, and realistic.

- 🤖 **Agentic Behavior**
  - Responds differently to *Confused*, *Chatty*, *Efficient*, and *Edge Case* users.
  - Redirects vague or off-topic answers to maintain interview flow.

- 📋 **Structured Feedback**
  - Scores (1–10) across:
    - Communication 🗣️  
    - Technical Knowledge 💻  
    - Confidence 💪  
    - Structure of Answers 🧩
  - Key strengths and improvement areas.
  - A two-line summary for overall performance.

- 💬 **Conversational UX**
  - Smooth typing animation for AI replies.
  - Real-time message display using `st.chat_message`.
  - Persistent session state.

---

## ⚙️ Setup Instructions

### 1️⃣ Prerequisites
- Python 3.10 or newer
- A [Google Gemini API key](https://aistudio.google.com/app/apikey)
- `pip` installed

### 2️⃣ Clone the Repository
```bash
git clone https://github.com/yug-sahni/interview-practice-partner.git
cd interview-practice-partner
```
### 3️⃣ Create a Virtual Environment
```
python -m venv venv
source venv/bin/activate       # macOS/Linux
venv\Scripts\activate          # Windows
```
### 4️⃣ Install Dependencies
```
pip install -r requirements.txt
```

### 5️⃣ Set Up Environment Variables
#### Create a .env file in the root directory and add your Gemini API key
```
GEMINI_API_KEY=your_gemini_api_key_here
```

### 6️⃣ Run the Backend (FastAPI)
```
uvicorn main:app --reload
```

### 7️⃣ Run the Frontend (Streamlit)
```
streamlit run frontend.py
```
---

## 🧱 Architecture Overview

### 🔹 System Design
| Layer | Technology | Purpose |
|-------|-------------|----------|
| **Frontend** | Streamlit | Provides chat interface, state management, and feedback visualization |
| **Backend** | FastAPI | Handles API routes, interview logic, and Gemini communication |
| **LLM Engine** | Google Gemini 2.5 Flash | Generates interview questions and structured feedback |
| **Session Storage** | Python Dictionary (in-memory) | Stores session context and Q&A history temporarily |

---

### 🔁 Data Flow

1. User selects **role**, **experience level**, and **interview type** in Streamlit.  
2. Streamlit calls the backend `/start_interview` endpoint.  
3. FastAPI creates a `session_id`, calls Gemini, and returns the **first question**.  
4. User answers → frontend calls `/answer`.  
5. Backend stores the response and generates the **next question** or marks the interview finished.  
6. Once complete, `/end_interview` generates **JSON feedback** with scores and insights.  
7. Streamlit displays results in a structured visual format.

![System Architecture](images/architecture.png)


---

## 🧩 Key Design Decisions

### 1️⃣ FastAPI for Backend
- High performance, async-ready.
- Clean route definitions and automatic `/docs` generation.
- Built-in data validation via Pydantic models.

### 2️⃣ Streamlit for Frontend
- Simple and interactive UI with `st.chat_message` and `st.chat_input`.
- Ideal for quick experimentation with conversational interfaces.

### 3️⃣ Google Gemini for LLM
- `gemini-2.5-flash` used for both **question generation** and **feedback evaluation**.  
- Prompting rules enforce:
  - One question at a time.  
  - Follow-up for vague answers.  
  - Professional tone within 2 sentences.  
  - Strict JSON output for feedback.

### 4️⃣ Session Management
- In-memory `SESSIONS` dict keeps track of session context.
- Lightweight for demonstration but extendable to Redis/DB.

### 5️⃣ Structured Feedback
- Gemini produces feedback like:
  ```json
  {
    "scores": {
      "communication": 8,
      "technical_knowledge": 7,
      "confidence": 9,
      "structure_of_answers": 8
    },
    "strengths": ["Good clarity", "Strong fundamentals"],
    "improvements": ["Add more details", "Work on concise answers"],
    "summary": "Excellent communicator with solid technical foundation."
  }
  ```

---

## 🧠 Conversation Quality & Agentic Behavior

| Persona | Behavior | AI Interviewer Response |
|----------|-----------|--------------------------|
| **Confused User** | Gives vague or unsure answers | Asks clarifying follow-up questions |
| **Efficient User** | Short, direct responses | Keeps questions concise and technical |
| **Chatty User** | Goes off-topic or verbose | Politely redirects to the main topic |
| **Edge Case User** | Inputs irrelevant text | Handles gracefully and stays on topic |

---

## 📊 Feedback Visualization

- Each skill is scored on a **1–10 scale**.  
- Color-coded progress bars in Streamlit:
  - 🟩 **Green (8–10)** → Excellent  
  - 🟨 **Yellow (5–7)** → Moderate  
  - 🟥 **Red (1–4)** → Needs Improvement  
- Uses emojis for each skill for intuitive feedback:
  - 🗣️ Communication  
  - 💻 Technical Knowledge  
  - 💪 Confidence  
  - 🧩 Structure of Answers

---

## 📂 Project Structure

```bash
interview-practice-partner/
│
├── main.py              # FastAPI backend with Gemini logic
├── frontend.py          # Streamlit frontend for chat interface
├── requirements.txt     # Dependencies list
├── .env.example         # Template for environment variables
├── .gitignore           # Ignored files (.env, venv/, cache)
└── README.md            # Documentation
```
---

## 🧰 Example `.env.example`

```env
# Rename this file to .env and add your Gemini API key
GEMINI_API_KEY=your_gemini_api_key_here
```
---

## 🔮 Future Enhancements

- Add persistent database (PostgreSQL/Redis) for storing user sessions and transcripts.  
- Integrate **voice-based Q&A** and **AI-narrated feedback**.  
- Support **multi-round interviews** (Technical + HR).  
- Allow exporting interview transcripts and feedback as **PDF reports**.  
- Deploy the complete system using **Docker** or **Streamlit Cloud**.  
- Introduce **analytics dashboards** for tracking candidate progress.  
- Expand support for **multiple AI models** (Gemini, GPT, Claude).

---

## 🏁 Summary

**AI Interview Practice Partner** delivers:  
- 🎯 Adaptive and context-aware interview simulation.  
- 🧠 Structured, transparent performance feedback.  
- 💬 Natural conversational flow using Gemini.  
- 🧩 Clean, modular architecture for scalability.

This project focuses on **conversation quality, agentic adaptability,** and **intelligent response control** — creating a realistic and instructive interview experience for learners and professionals alike.

---

**Author:** [Yug Sahni](https://github.com/yug-sahni)   
🧠 Built with FastAPI • Streamlit • Gemini • Python
