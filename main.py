from fastapi import FastAPI, UploadFile, File, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from ingestion import process_pdf
from vector_store import create_vector_store
from generator import generate_answer

import shutil, os

app = FastAPI()
db = None
UPLOAD_DIR = "data"
os.makedirs(UPLOAD_DIR, exist_ok=True)

# Allow CORS for Streamlit frontend
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"]
)

@app.get("/")
def root():
    return {"message": "AI Document Chatbot API running. Use /docs or Streamlit frontend."}

@app.post("/upload/")
async def upload_file(file: UploadFile = File(...)):
    global db
    try:
        # Save file
        file_path = os.path.join(UPLOAD_DIR, file.filename)
        with open(file_path, "wb") as f:
            shutil.copyfileobj(file.file, f)

        # Process PDF
        chunks = process_pdf(file_path)
        if not chunks:
            raise HTTPException(status_code=400, detail="No text found in PDF")

        # Create vector store
        db = create_vector_store(chunks)
        return {"message": "File uploaded successfully"}
    except Exception as e:
        print("Upload Error:", e)
        raise HTTPException(status_code=500, detail=str(e))

@app.post("/ask/")
async def ask_question(query: str):
    global db
    if not db:
        raise HTTPException(status_code=400, detail="No documents uploaded")
    try:
        # Retrieve relevant chunks
        docs = db.similarity_search(query, k=3)
        # Generate answer using LLM
        answer = generate_answer(docs, query)
        return {"answer": answer}
    except Exception as e:
        print("Ask Error:", e)
        raise HTTPException(status_code=500, detail=str(e))