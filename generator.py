import os
from dotenv import load_dotenv

# Load .env first
load_dotenv()

# Choose LLM
USE_GROQ = True  # False = Gemini

if USE_GROQ:
    from groq import Groq
    groq_api_key = os.getenv("GROQ_API_KEY")

    if not groq_api_key:
        raise ValueError("GROQ_API_KEY not set! Put it in environment or .env file")

    groq_client = Groq(api_key=groq_api_key)

    def generate_answer(docs, query):
        context = "\n".join([doc.page_content for doc in docs])
        messages = [
            {"role": "system", "content": "You are a helpful assistant."},
            {"role": "user", "content": f"Context:\n{context}\n\nQuestion: {query}"}
        ]
        response = groq_client.chat.completions.create(
            model="openai/gpt-oss-20b",
            messages=messages,
            temperature=0.2,
            max_completion_tokens=500
        )
        return response.choices[0].message.content

else:
    import google.generativeai as genai
    google_api_key = os.getenv("GOOGLE_API_KEY")
    if not google_api_key:
        raise ValueError("GOOGLE_API_KEY not set! Put it in environment or .env file")

    genai.configure(api_key=google_api_key)

    def generate_answer(docs, query):
        context = "\n".join([doc.page_content for doc in docs])
        prompt = f"Context:\n{context}\n\nQuestion: {query}"
        response = genai.chat.create(
            model="gemini-1.5",
            messages=[{"author": "user", "content": prompt}]
        )
        return response.last