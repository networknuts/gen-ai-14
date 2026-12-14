from pathlib import Path

from dotenv import load_dotenv
from langchain_text_splitters import RecursiveCharacterTextSplitter
from langchain_openai import OpenAIEmbeddings
from langchain_qdrant import QdrantVectorStore

load_dotenv()

# 1. Load the fictional bank policies.
text = Path("bank_docs.txt").read_text()

# 2. Split the text into chunks, just like the class example.
splitter = RecursiveCharacterTextSplitter(chunk_size=800, chunk_overlap=0)
chunks = splitter.create_documents([text], metadatas=[{"source": "bank_docs.txt"}])

# 3. Embed and store the chunks in Qdrant.
embeddings = OpenAIEmbeddings(model="text-embedding-3-small")
QdrantVectorStore.from_documents(
    chunks,
    embeddings,
    url="http://localhost:6333",
    collection_name="bank_policies",
    force_recreate=True,  # Rebuild only this demo collection.
)
print("Bank policies saved to Qdrant.")
