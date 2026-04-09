import streamlit as st
import requests

st.set_page_config(page_title="📄 AI Document Chatbot", page_icon="🤖", layout="wide")
st.title("📄 AI Document Chatbot")
st.write("Upload PDF documents and ask questions. Uses Groq or Gemini LLM!")

# Sidebar for upload
st.sidebar.header("Upload PDF")
uploaded_file = st.sidebar.file_uploader("Upload PDF", type=["pdf"])

if uploaded_file:
    files = {"file": (uploaded_file.name, uploaded_file, "application/pdf")}
    try:
        response = requests.post("http://127.0.0.1:8000/upload/", files=files)
        if response.status_code == 200:
            st.sidebar.success("File uploaded successfully!")
        else:
            st.sidebar.error(f"Error uploading file! Status: {response.status_code}")
            st.sidebar.text(response.text)
    except Exception as e:
        st.sidebar.error(f"Error uploading file: {e}")

# Chat history
if "history" not in st.session_state:
    st.session_state.history = []

query = st.text_input("Ask a question about your document:")

if st.button("Ask"):
    if not query:
        st.warning("Please enter a question!")
    else:
        with st.spinner("AI is thinking..."):
            try:
                res = requests.post("http://127.0.0.1:8000/ask/", params={"query": query})
                answer = res.json().get("answer", "No answer returned")
                st.session_state.history.append((query, answer))
            except Exception as e:
                st.error(f"Error: {e}")

# Display chat
for q, a in st.session_state.history:
    st.markdown(f"**You:** {q}")
    st.markdown(f"**AI:** {a}")
    st.markdown("---")