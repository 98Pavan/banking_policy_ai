import chromadb
from dotenv import load_dotenv
from langchain_google_genai import (
    GoogleGenerativeAIEmbeddings,
    ChatGoogleGenerativeAI,
)

load_dotenv()

embeddings = GoogleGenerativeAIEmbeddings(
    model="models/gemini-embedding-001"
)

client = chromadb.PersistentClient(path="database")
collection = client.get_collection("banking_policies_real")

question = "What is the minimum loan age?"

results = collection.query(
    query_embeddings=[embeddings.embed_query(question)],
    n_results=1
)

context = "\n".join(results["documents"][0])

llm = ChatGoogleGenerativeAI(model="gemini-2.5-flash")

prompt = f"""
Answer using only the banking policy below.
If the answer is missing, say you don't know.

Policy: {context}
Question: {question}
"""

response = llm.invoke(prompt)
if isinstance(response.content, list):
    for block in response.content:
        if block.get("type") == "text":
            print(block["text"])
else:
    print(response.content)