from dotenv import load_dotenv
from langchain_openai import OpenAIEmbeddings
from langchain_qdrant import QdrantVectorStore

load_dotenv()
embeddings = OpenAIEmbeddings(model="text-embedding-3-small")
qdrant = QdrantVectorStore.from_existing_collection(
    embedding=embeddings,
    collection_name="bank_policies",
    url="http://localhost:6333",
)


def retrieve(query: str):
    chunks = qdrant.similarity_search(query, k=2)
    return "\n\n".join(
        f"Source: {chunk.metadata['source']}\n{chunk.page_content}" for chunk in chunks
    )
