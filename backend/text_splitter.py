from langchain_text_splitters import RecursiveCharacterTextSplitter

text = """
Minimum loan age is 21 years.
Maximum loan age is 60 years.
Identity and income proofs are required.
"""

splitter = RecursiveCharacterTextSplitter(
    chunk_size=50,
    chunk_overlap=10
)

chunks = splitter.split_text(text)

for chunk in chunks:
    print(chunk)
    print("------")