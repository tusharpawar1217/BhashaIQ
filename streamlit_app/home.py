"""
Home page for Streamlit chat interface.
"""

import streamlit as st

st.set_page_config(
    page_title="Adaptive RAG - Resume Q&A",
    page_icon="💼",
    layout="wide"
)

# Simple session initialization
if "session_id" not in st.session_state:
    import uuid
    st.session_state["session_id"] = str(uuid.uuid4())

st.title("💼 Adaptive RAG - Resume Q&A Assistant")
st.markdown("### Upload your resume and ask questions!")

st.info("👈 Use the sidebar to upload documents and navigate to the chat page.")

st.markdown("""
## How to Use:

1. **Upload Resume**: Go to sidebar → Upload your resume (PDF or TXT)
2. **Ask Questions**: Navigate to Chat page from sidebar
3. **Get Answers**: Ask questions about your resume!

## Example Questions:
- What is my work experience?
- What skills do I have?
- Tell me about my education
- What programming languages do I know?
- Summarize my resume
""")

# Show session info
with st.expander("ℹ️ Session Info"):
    st.write(f"Session ID: `{st.session_state['session_id']}`")
    st.write("Your session is active and ready!")


# Step 3: Handle login/account creation
if submit:
    if not username or not password:
        st.error("Username and password required.")
    else:
        if mode == "Create Account":
            success = create_user(username, password, st.session_state["session_id"])
            if success:
                st.success("User created. Please log in.")
            else:
                st.error("User creation failed.")
        else:
            response = login_user(username, password, st.session_state["session_id"])
            if response and response.get("jwt"):
                st.session_state["jwt_token"] = response["jwt"]
                st.session_state["username"] = username
                st.switch_page("pages/Chat.py")
            else:
                st.error("Login failed. Downstream API error: Received empty JWT token.")

# Debug logs section
with st.expander("📜 Debug Logs"):
    try:
        with open("app.log", "r") as log_file:
            st.text(log_file.read())
    except FileNotFoundError:
        st.warning("Log file not found yet.")
