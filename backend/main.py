import os
import io
import uuid

import chromadb
from fastapi import FastAPI, UploadFile, File, HTTPException
from pydantic import BaseModel
from pypdf import PdfReader
from google import genai
from dotenv import load_dotenv

load_dotenv()

app = FastAPI(title="Banking Policy AI Assistant")

client = genai.Client(
    api_key=os.getenv("GEMINI_API_KEY")
)

db = chromadb.PersistentClient(path="database")

collection = db.get_or_create_collection(
    name="banking_policies_v2"
)

MODEL = os.getenv("GEMINI_MODEL", "gemini-3.5-flash-lite")


class Question(BaseModel):
    question: str


class PolicyAnswer(BaseModel):
    answer: str
    source_ids: list[int]


@app.get("/")
def home():
    return {"message": "Banking Policy AI Backend Running"}


@app.post("/upload")
async def upload_pdf(file: UploadFile = File(...)):

    if not file.filename.lower().endswith(".pdf"):
        raise HTTPException(400, "Only PDF files are allowed")

    content = await file.read()
    reader = PdfReader(io.BytesIO(content))

    count = 0

    for page_number, page in enumerate(reader.pages, start=1):
        text = page.extract_text() or ""

        for i in range(0, len(text), 800):
            chunk = text[i:i + 1000].strip()

            if not chunk:
                continue

            collection.add(
                ids=[str(uuid.uuid4())],
                documents=[chunk],
                metadatas=[{
                    "source": file.filename,
                    "page": page_number
                }]
            )

            count += 1

    return {
        "message": "PDF uploaded successfully",
        "chunks": count
    }


@app.post("/ask")
def ask_question(data: Question):

    total = collection.count()

    if total == 0:
        raise HTTPException(400, "Upload a policy PDF first")

    question = data.question.lower()

    if any(word in question for word in [
        "all", "three", "policies", "every"
    ]):
        n_results = total
    else:
        n_results = min(10, total)

    results = collection.query(
        query_texts=[data.question],
        n_results=n_results
    )

    documents = results["documents"][0]
    metadata = results["metadatas"][0]

    context = ""

    for i, document in enumerate(documents):
        context += (
            f"\n[Source {i}]\n"
            f"Document: {metadata[i]['source']}\n"
            f"Page: {metadata[i]['page']}\n"
            f"Content: {document}\n"
        )

    prompt = f"""
    You are a helpful banking policy assistant.

    Understand customer questions even if their
    grammar or spelling is imperfect.

    Examples:
    - What is the fixed policy? = Fixed Deposit Policy
    - Tell me about FD = Fixed Deposit Policy
    - I want three policy = Explain all three policies
    - Savings rules = Savings Account Policy
    - Credit card rules = Credit Card Policy
    
    Format your answer clearly:
    - Use a numbered list for policy details.
    - Put each policy detail on a separate line.
    - Use short, simple sentences.
    - Use headings when explaining multiple policies.
    - Avoid long paragraphs.
    
    Answer naturally using only the provided context.
    Never invent banking rules.

    Return source IDs actually used.

    If information is unavailable, say:
    "The answer is unavailable in the provided policy context."
    Return an empty source_ids list in that case.

    Policy context:
    {context}

    Question:
    {data.question}
    """

    response = client.models.generate_content(
        model=MODEL,
        contents=prompt,
        config={
            "response_mime_type": "application/json",
            "response_schema": PolicyAnswer
        }
    )

    result = PolicyAnswer.model_validate_json(response.text)

    sources = []
    seen = set()

    for i in result.source_ids:
        if 0 <= i < len(metadata):
            source = metadata[i]
            key = (source["source"], source["page"])

            if key not in seen:
                seen.add(key)
                sources.append(source)

    return {
        "answer": result.answer,
        "sources": sources
    }