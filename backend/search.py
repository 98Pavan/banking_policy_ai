import chromadb
from dotenv import load_dotenv
from langchain_google_genai import GoogleGenerativeAIEmbeddings

load_dotenv()

embeddings = GoogleGenerativeAIEmbeddings(
    model="models/gemini-embedding-001"
)

client = chromadb.PersistentClient(path="database")

collection = client.get_collection(
    name="banking_policies_real"
)

question = "What is the minimum loan age?"

vector = embeddings.embed_query(question)

results = collection.query(
    query_embeddings=[vector],
    n_results=1
)

print(results["documents"][0])