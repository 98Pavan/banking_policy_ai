import chromadb
from dotenv import load_dotenv
from langchain_google_genai import GoogleGenerativeAIEmbeddings

load_dotenv()

embeddings = GoogleGenerativeAIEmbeddings(
    model="models/gemini-embedding-001"
)

client = chromadb.PersistentClient(path="database")

collection = client.get_or_create_collection(
    name="banking_policies_real"
)

text = "Minimum loan age is 21 years."

vector = embeddings.embed_query(text)

collection.upsert(
    ids=["policy_1"],
    documents=[text],
    embeddings=[vector]
)

print("Policy stored successfully!")