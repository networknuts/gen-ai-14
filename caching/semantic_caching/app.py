from dotenv import load_dotenv
from openai import OpenAI 
import redis
import hashlib
import uuid
from qdrant_client import QdrantClient, models

# SETUP THE ENVIRONMENT
load_dotenv()
openai = OpenAI()

redis_client = redis.Redis(
    host="localhost",
    port=6379,
    decode_responses=True
)

qdrant = QdrantClient(url="http://localhost:6333")
COLLECTION = "cache"

# STEP 1: CREATE QDRANT COLLECTION IF IT DOES NOT EXIST
def init_qdrant():
    if not qdrant.collection_exists(COLLECTION):
        qdrant.create_collection(
            collection_name=COLLECTION,
            vectors_config=models.VectorParams(
                size=1536,
                distance=models.Distance.COSINE
            )
        )

# STEP 2: CONVERT USER PROMPT INTO REDIS HASH
def convert_hash(prompt: str):
    normalized_prompt = prompt.strip().lower()
    hashed_prompt = hashlib.sha256(normalized_prompt.encode()).hexdigest()
    return hashed_prompt

# STEP 3: CREATE EMBEDDING FOR PROMPT
def get_embedding(prompt: str):
    response = openai.embeddings.create(
        model="text-embedding-3-small",
        input=prompt
    )
    return response.data[0].embedding

# STEP 4: ASK LLM FOR RESPONSE
def ask_llm(prompt: str):
    response = openai.responses.create(
        model="gpt-6-luna",
        input=prompt
    )
    return response.output_text

# STEP 5: SAVE PROMPT + ANSWER TO QDRANT
def save_to_qdrant(prompt,embedding,answer):
    qdrant.upsert(
        collection_name=COLLECTION,
        points=[
            models.PointStruct(
                id=str(uuid.uuid4()),
                payload={
                    "prompt": prompt,
                    "answer": answer
                },
                vector=embedding
            )
        ]
    )

# STEP 6: SEARCH QDRANT FOR SIMILAR DATA
def search_qdrant(embedding):
    result = qdrant.query_points(
        collection_name=COLLECTION,
        query=embedding,
        limit=1
    )
    if result.points and result.points[0].score > 0.8:
        return result.points[0].payload["answer"]
    else:
        return None

# STEP 7: COMBINE ABOVE FUNCTIONS INTO A LOGIC
def get_answer(prompt):
    #1. CONVERT PROMPT INTO REDIS HASH USING CONVERT_HASH
    key = convert_hash(prompt)
    cached_output = redis_client.get(key)
    if cached_output:
        print("REDIS CACHE HIT")
        return cached_output
    #2. CONVERT PROMPT INTO VECTOR EMBEDDING
    embedding = get_embedding(prompt)
    #3. SEARCH QDRANT FOR SIMILAR VECTORS
    cached_output = search_qdrant(embedding)
    if cached_output:
        print("QDRANT CACHE HIT")
        #4. SAVE TO REDIS FOR FUTURE
        redis_client.set(key,cached_output)
        return cached_output
    #5. INVOKE LLM CALL
    print("INVOKING LLM CALL")
    answer = ask_llm(prompt)
    #6. SAVE TO REDIS
    redis_client.set(key,answer)
    #7. SAVE TO QDRANT
    save_to_qdrant(prompt,embedding,answer)
    return answer

# INITIALIZE THE VECTOR DATABASE
init_qdrant()

# EXECUTE THE LOGIC
human_query = input("Enter query: ")
print("\nAI RESPONSE\n")
print(get_answer(human_query))