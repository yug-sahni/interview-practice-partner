# 🎯 AI Interview Practice Partner (Gemini Edition)

An AI-powered mock interview assistant that conducts realistic interviews for various roles, adapts to different user personas, and provides structured feedback at the end.

The app uses:
- **FastAPI** as the backend
- **Streamlit** as the frontend
- **Google Gemini 2.5 Flash** for question generation and feedback
- In-memory session management for conversational context

---

## 🚀 Features

- **Configurable interview setup**
  - Choose role (e.g., Backend Engineer, Data Scientist, etc.)
  - Select experience level (Junior / Mid / Senior)
  - Pick interview type: `technical`, `behavioral`, or `mixed`

- **Realistic conversational flow**
  - One interview question at a time
  - Follow-up questions when answers are vague
  - Short, professional question style (max 2 sentences)
  - Typing animation for more natural AI responses

- **Multiple user personas**
  - Confused user → agent asks clarifying follow-ups
  - Efficient user → concise Q&A, minimal fluff
  - Chatty user → interviewer keeps pulling back to focus
  - Edge cases → invalid inputs / off-topic behavior handled gracefully

- **Structured feedback**
  - 1–10 scores for:
    - Communication
    - Technical knowledge
    - Confidence
    - Structure of answers
  - 2 key strengths
  - 2 areas for improvement
  - Short summary of overall performance
  - Visual score bars in the frontend

---

## 🧱 Architecture Overview

This project follows a simple **client–server architecture**:

- **Frontend (Streamlit)**
  - Renders the UI (sidebar controls, chat interface, feedback)
  - Stores state in `st.session_state`:
    - `session_id` – maps to backend session
    - `chat_history` – full list of messages
    - `finished` – whether interview is over
  - Communicates with backend via HTTP:
    - `POST /start_interview`
    - `POST /answer`
    - `GET /end_interview`

- **Backend (FastAPI)**
  - Exposes REST endpoints
  - Uses a global `SESSIONS` dict for in-memory session storage
  - Integrates with Google Gemini for:
    - Question generation during interview
    - Structured feedback JSON at the end

- **LLM (Gemini 2.5 Flash)**
  - Generates interview questions with prompts enforcing:
    - One question at a time
    - Short, realistic tone
    - Follow-up questions for vague answers
  - Produces **JSON feedback** that is cleaned and parsed by the backend

### High-Level Flow

1. User configures role, level, interview type in Streamlit.
2. Frontend calls `POST /start_interview` → backend:
   - Creates a session ID
   - Generates first question via Gemini
   - Returns question + session ID
3. User answers → `POST /answer`:
   - Backend saves answer
   - If max questions not reached → generates next question
   - If max questions reached → interview marked `finished = true`
4. On “Get Feedback” → `GET /end_interview`:
   - Backend builds transcript
   - Sends transcript to Gemini with a strict “return JSON” prompt
   - Cleans and parses JSON
   - Returns structured feedback to frontend
5. Frontend visualizes feedback with custom score bars and lists.

---

## 📂 Project Structure

```text
.
├── main.py           # FastAPI backend (Gemini integration, routes, sessions)
├── frontend.py       # Streamlit frontend (UI, chat, feedback visualization)
├── requirements.txt  # Python dependencies
├── .env.example      # Example env file (for GEMINI_API_KEY)
└── README.md
```# ai-interview-practice-partner
