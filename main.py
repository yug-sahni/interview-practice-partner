from fastapi import FastAPI
from pydantic import BaseModel
import uuid, os
from dotenv import load_dotenv
import google.generativeai as genai
from fastapi.responses import JSONResponse


# Load .env file
load_dotenv()
genai.configure(api_key=os.getenv("GEMINI_API_KEY"))

app = FastAPI(title="Interview Practice Partner")

# In-memory sessions
SESSIONS = {}


# -------------------- MODELS --------------------

class StartInterviewRequest(BaseModel):
    role: str
    level: str
    interview_type: str


class StartInterviewResponse(BaseModel):
    session_id: str
    question: str
    interviewer_comment: str | None = None


class AnswerRequest(BaseModel):
    session_id: str
    answer: str


class AnswerResponse(BaseModel):
    question: str | None = None
    interviewer_comment: str | None = None
    finished: bool = False


# -------------------- GEMINI HELPER --------------------

def generate_interview_question(role, level, interview_type, history):
    """
    Use Gemini API to generate the next interview question.
    """

    prompt = f"""
    You are a professional interviewer for a {level} {role} position.
    Type of interview: {interview_type} (technical / behavioral / mixed).

    Rules:
    - Ask ONE question at a time.
    - If previous answer was vague, ask a follow-up question.
    - Keep tone professional, realistic, and short (max 2 sentences).
    - Return only the question text, no greetings or formatting.
    """

    # Add history context
    history_text = ""
    for i, qa in enumerate(history, start=1):
        if qa["answer"]:
            history_text += f"Q{i}: {qa['question']}\nA{i}: {qa['answer']}\n"

    full_prompt = f"{prompt}\n\nPrevious conversation:\n{history_text}\n\nGenerate the next question."

    model = genai.GenerativeModel("gemini-2.5-flash")

    response = model.generate_content(full_prompt)

    question = response.text.strip() if response.text else "Could you tell me more about your experience?"
    return question


def generate_feedback(role, qa_list):
    """
    Use Gemini API to generate interview feedback.
    """
    transcript = "\n".join([f"Q{i+1}: {qa['question']}\nA{i+1}: {qa['answer']}" for i, qa in enumerate(qa_list)])
    prompt = f"""
    You are an expert HR interviewer.
    Role: {role}

    Evaluate this candidate based on the transcript below.
    Give:
    - Scores (1-10) for communication, technical knowledge, confidence, and structure.
    - 2 strengths.
    - 2 areas for improvement.
    - A 2-line summary feedback.

    Transcript:
    {transcript}
    """

    model = genai.GenerativeModel("gemini-2.5-flash")
    response = model.generate_content(prompt)
    return response.text.strip()


# -------------------- ROUTES --------------------

@app.get("/")
def root():
    return {"message": "Interview Practice Partner (Gemini) is running!"}


@app.post("/start_interview", response_model=StartInterviewResponse)
def start_interview(req: StartInterviewRequest):
    session_id = str(uuid.uuid4())
    SESSIONS[session_id] = {
        "role": req.role,
        "level": req.level,
        "interview_type": req.interview_type,
        "qa": []
    }

    first_question = generate_interview_question(req.role, req.level, req.interview_type, [])
    SESSIONS[session_id]["qa"].append({"question": first_question, "answer": None})

    return StartInterviewResponse(
        session_id=session_id,
        question=first_question,
        interviewer_comment="Take your time and answer in 3–4 sentences."
    )


@app.post("/answer", response_model=AnswerResponse)
def answer(req: AnswerRequest):
    session = SESSIONS.get(req.session_id)
    if not session:
        return AnswerResponse(question=None, interviewer_comment="Invalid session ID", finished=True)

    qa_list = session["qa"]

    # Save the answer for the last question
    if qa_list and qa_list[-1]["answer"] is None:
        qa_list[-1]["answer"] = req.answer

    # ✅ If this was the 5th question, just thank the user — don’t skip feedback
    if len(qa_list) >= 3:
        return AnswerResponse(
            question=None,
            interviewer_comment="Thanks for sharing your answer. That concludes our interview. You can now click 'Get Feedback' for your performance summary.",
            finished=True
        )

    # Otherwise, generate next question
    next_question = generate_interview_question(
        session["role"],
        session["level"],
        session["interview_type"],
        qa_list
    )

    qa_list.append({"question": next_question, "answer": None})

    return AnswerResponse(
        question=next_question,
        interviewer_comment="Good response. Let's continue.",
        finished=False
    )

@app.get("/end_interview")
def end_interview(session_id: str):
    session = SESSIONS.get(session_id)
    if not session:
        return {"error": "Invalid session ID"}

    qa = session["qa"]
    transcript = "\n".join(
        [f"Q{i+1}: {qa['question']}\nA{i+1}: {qa['answer']}" for i, qa in enumerate(qa)]
    )

    prompt = f"""
    You are an expert HR interviewer evaluating a candidate for a {session['role']} role.

    Based on this interview transcript, return feedback in valid JSON format with the following keys:
    - "scores": An object with keys "communication", "technical_knowledge", "confidence", and "structure_of_answers" (each scored 1–10)
    - "strengths": A list of 2 strengths
    - "improvements": A list of 2 areas for improvement
    - "summary": A short 2-line summary of the candidate's performance.

    Transcript:
    {transcript}

    Make sure your response is ONLY raw JSON.
    """

    model = genai.GenerativeModel("models/gemini-2.5-flash")
    response = model.generate_content(prompt)

    # 🧠 JSON cleaner (paste here)
    import json, re
    raw_text = response.text.strip()
    cleaned_text = re.sub(r"^```(json)?|```$", "", raw_text, flags=re.MULTILINE).strip()

    try:
        feedback = json.loads(cleaned_text)
    except json.JSONDecodeError:
        feedback = {"error": "Invalid JSON from AI", "raw_text": raw_text}

    return JSONResponse(content=feedback)

