import os
from dotenv import load_dotenv
from langchain_google_genai import GoogleGenerativeAIEmbeddings

load_dotenv()

embeddings = GoogleGenerativeAIEmbeddings(
    model="models/gemini-embedding-001"
)

text = "Minimum loan age is 21 years."

vector = embeddings.embed_query(text)

print("Embedding:", vector[:10])
print("Vector length:", len(vector))