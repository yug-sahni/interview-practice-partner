import streamlit as st
import requests
import time


# ==============================
# CONFIG
# ==============================
API_BASE = "http://127.0.0.1:8000"  # Your FastAPI backend URL

st.set_page_config(page_title="AI Interview Practice Partner", page_icon="🎙️", layout="wide")
st.title("🎯 AI Interview Practice Partner (Gemini Edition)")

st.markdown("""
Welcome to your **mock interview assistant**.  
Select your desired role and start a realistic AI-powered interview.  
""")

# ==============================
# SIDEBAR SETTINGS
# ==============================
st.sidebar.header("🧠 Interview Setup")
role = st.sidebar.text_input("Role", value="Software Engineer")
level = st.sidebar.selectbox("Experience Level", ["Junior", "Mid", "Senior"])
interview_type = st.sidebar.selectbox("Interview Type", ["technical", "behavioral", "mixed"])

# Session state
if "session_id" not in st.session_state:
    st.session_state.session_id = None
if "chat_history" not in st.session_state:
    st.session_state.chat_history = []
if "finished" not in st.session_state:
    st.session_state.finished = False


# ==============================
# START INTERVIEW
# ==============================
if st.sidebar.button("🚀 Start Interview"):
    st.session_state.chat_history.clear()
    st.session_state.finished = False

    payload = {
        "role": role,
        "level": level,
        "interview_type": interview_type
    }

    with st.spinner("Preparing your first question..."):
        res = requests.post(f"{API_BASE}/start_interview", json=payload)
        if res.status_code == 200:
            data = res.json()
            st.session_state.session_id = data["session_id"]
            first_q = data["question"]
            st.session_state.chat_history.append(("AI", first_q))
        else:
            st.error("Error starting interview. Please check if FastAPI is running.")


# ==============================
# CHAT DISPLAY
# ==============================
chat_container = st.container()

with chat_container:
    for sender, msg in st.session_state.chat_history:
        if sender == "AI":
            st.chat_message("assistant").write(msg)
        else:
            st.chat_message("user").write(msg)

# ==============================
# USER INPUT
# ==============================
if st.session_state.session_id and not st.session_state.finished:
    user_input = st.chat_input("Your answer here...")

    if user_input:
        # Add user's message
        st.session_state.chat_history.append(("You", user_input))
        st.chat_message("user").write(user_input)

        # Send to backend
        payload = {"session_id": st.session_state.session_id, "answer": user_input}
        with st.spinner("AI is responding..."):
            res = requests.post(f"{API_BASE}/answer", json=payload)

        if res.status_code == 200:
            data = res.json()

            if data["finished"]:
                ai_text = data["interviewer_comment"]
                st.session_state.finished = True
            else:
                ai_text = data["question"]

            # Add AI message to history (for persistence)
            st.session_state.chat_history.append(("AI", ai_text))

            # Typing animation effect
            placeholder = st.chat_message("assistant").empty()
            displayed_text = ""
            for ch in ai_text:
                displayed_text += ch
                placeholder.write(displayed_text)
                time.sleep(0.02)  # adjust typing speed (0.02–0.05 for realism)

            st.rerun()


        else:
            st.error("Error: couldn't fetch AI response.")



# ==============================
# END INTERVIEW + FEEDBACK
# ==============================
if st.session_state.finished and st.sidebar.button("📋 Get Feedback"):
    with st.spinner("Generating structured feedback..."):
        res = requests.get(f"{API_BASE}/end_interview", params={"session_id": st.session_state.session_id})
        if res.status_code == 200:
            try:
                data = res.json()
            except Exception as e:
                st.error(f"Error parsing response: {e}")
                st.text(res.text)
                st.stop()

            # ✅ Check if valid structured feedback
            if isinstance(data, dict) and "scores" in data:
                st.subheader("🧾 Interview Feedback Summary")

                # ======================================
                # 🎨 Enhanced Feedback Visualization
                # ======================================
                st.markdown("### 📊 **Interview Performance Breakdown**")

                emoji_map = {
                    "communication": "🗣️",
                    "technical_knowledge": "💻",
                    "confidence": "💪",
                    "structure_of_answers": "🧩"
                }

                def color_for_score(score):
                    if score >= 8:
                        return "#4CAF50"  # green
                    elif score >= 5:
                        return "#FFC107"  # yellow
                    else:
                        return "#F44336"  # red

                for skill, score in data["scores"].items():
                    # Clean up skill label for nice capitalization
                    skill_label = skill.replace("_", " ").capitalize()

                    # Emoji + label alignment
                    label = f"{emoji_map.get(skill, '🔹')} <b>{skill_label}</b>"

                    # Dynamic bar color
                    color = color_for_score(score)

                    # Stylish line layout
                    st.markdown(
                        f"""
                        <div style="margin-bottom:18px; font-family: 'Segoe UI', sans-serif;">
                            <div style="display:flex; justify-content:space-between; align-items:center;">
                                <div style="font-size:16px;">{label}</div>
                                <div style="font-size:15px; font-weight:600;">{score}/10</div>
                            </div>
                            <div style="background-color:#e0e0e0; border-radius:10px; overflow:hidden; height:12px; margin-top:4px;">
                                <div style="width:{score*10}%; background-color:{color}; height:100%; border-radius:10px;"></div>
                            </div>
                        </div>
                        """,
                        unsafe_allow_html=True
                    )


                # Strengths
                st.markdown("### 💪 **Key Strengths**")
                for s in data.get("strengths", []):
                    st.markdown(f"- ✅ {s}")

                # Improvements
                st.markdown("### ⚠️ **Areas for Improvement**")
                for i in data.get("improvements", []):
                    st.markdown(f"- 🔧 {i}")

                # Summary
                st.markdown("### 🧭 **Overall Summary**")
                st.info(data.get("summary", "No summary provided."))

            else:
                st.error("Couldn't parse structured feedback.")
                st.json(data)
        else:
            st.error("Error fetching feedback.")
