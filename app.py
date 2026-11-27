
import os
import streamlit as st
from dotenv import load_dotenv
from google import genai
from google.genai import types

# Load API key
load_dotenv()

# Page configuration
st.set_page_config(
    page_title="AI Study Buddy",
    page_icon="📚",
    layout="centered"
)

# Application styling
st.markdown("""
<style>
.stApp {
    background-color: #101827;
    color: white;
}
h1 {
    text-align: center;
    color: #60A5FA;
}
.subtitle {
    text-align: center;
    color: #CBD5E1;
}
.stChatMessage {
    border-radius: 12px;
}
</style>
""", unsafe_allow_html=True)

# App heading
st.title("📚 AI Study Buddy")
st.markdown(
    '<p class="subtitle">Your Personal AI Learning Assistant</p>',
    unsafe_allow_html=True
)

# Gemini configuration
API_KEY = os.getenv("GEMINI_API_KEY")
MODEL = "gemini-3.8-flash"

SYSTEM_PROMPT = """
You are AI Study Buddy, a helpful educational assistant.

Your responsibilities:
1. Explain academic topics in simple English.
2. Give clear, step-by-step explanations.
3. Provide useful examples.
4. Summarize study materials.
5. Generate practice quizzes.
6. Help students understand programming concepts.

Keep answers organized, accurate and student-friendly.
If you are unsure about something, say so.
"""

# Check API key
if not API_KEY:
    st.error(
        "Gemini API key not found. "
        "Please add GEMINI_API_KEY to your .env file."
    )
    st.stop()

# Connect to Gemini
try:
    client = genai.Client(api_key=API_KEY)
except Exception as error:
    st.error(f"Connection error: {error}")
    st.stop()


# Create a new chat
def create_chat():
    return client.chats.create(
        model=MODEL,
        config=types.GenerateContentConfig(
            system_instruction=SYSTEM_PROMPT,
            temperature=0.7,
            max_output_tokens=1500
        )
    )


# Initialize session state
if "messages" not in st.session_state:
    st.session_state.messages = []

if "chat" not in st.session_state:
    st.session_state.chat = create_chat()


# Sidebar
with st.sidebar:
    st.header("⚙️ Study Settings")

    mode = st.selectbox(
        "Choose Study Mode",
        [
            "General Chat",
            "Explain a Topic",
            "Summarize a Topic",
            "Generate Quiz"
        ]
    )

    st.divider()

    st.write("### Features")
    st.write("💬 Ask Academic Questions")
    st.write("📖 Simple Explanations")
    st.write("📝 Topic Summaries")
    st.write("❓ Practice Quizzes")

    st.divider()

    if st.button("🗑️ Clear Chat", use_container_width=True):
        st.session_state.messages = []
        st.session_state.chat = create_chat()
        st.rerun()

    st.caption("AI Study Buddy | Mini Project")


# Display previous conversation
for message in st.session_state.messages:
    with st.chat_message(message["role"]):
        st.markdown(message["content"])


# Welcome message
if not st.session_state.messages:
    st.info(
        "Welcome! Ask me anything about your studies. "
        "I am here to help you learn."
    )


# Chat input
user_input = st.chat_input("Ask your study question here...")

if user_input:

    # Prepare prompt according to selected mode
    if mode == "Explain a Topic":
        prompt = (
            "Explain this topic in simple English with "
            "examples and important points: " + user_input
        )

    elif mode == "Summarize a Topic":
        prompt = (
            "Summarize the following topic into short, "
            "easy-to-understand study notes: " + user_input
        )

    elif mode == "Generate Quiz":
        prompt = (
            "Create 5 multiple-choice questions about "
            "this topic. Give 4 options for each question "
            "and provide the correct answers at the end: "
            + user_input
        )

    else:
        prompt = user_input

    # Display user message
    with st.chat_message("user"):
        st.markdown(user_input)

    st.session_state.messages.append(
        {"role": "user", "content": user_input}
    )

    # Generate AI response
    with st.chat_message("assistant"):
        with st.spinner("AI Study Buddy is thinking..."):

            try:
                response = st.session_state.chat.send_message(
                    prompt
                )

                answer = response.text or "No response received."

                st.markdown(answer)

                st.session_state.messages.append(
                    {
                        "role": "assistant",
                        "content": answer
                    }
                )

            except Exception as error:
                st.error(
                    "Something went wrong. Please check your "
                    "internet connection, API key and model access."
                )
                st.caption(str(error))
