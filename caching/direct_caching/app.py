from dotenv import load_dotenv
from openai import OpenAI 
import redis 
import hashlib 

# SETUP THE ENVIRONMENT
load_dotenv()
client = OpenAI()

redis_client = redis.Redis(
    host="localhost",
    port=6379,
    decode_responses=True
)

# STEP 1: CREATE A HASHING STRATEGY
def convert_hash(prompt: str):
    normalized_prompt = prompt.strip().lower()
    hashed_prompt = hashlib.sha256(normalized_prompt.encode()).hexdigest()
    return hashed_prompt

# STEP 2: LLM RESPONSE LOGIC
def ask_llm(prompt: str):
    response = client.responses.create(
        model="gpt-6-luna",
        input=prompt
    )
    return response.output_text

# STEP 3: MAIN LOGIC
def get_answer(prompt: str):
    key = convert_hash(prompt)
    cached_output = redis_client.get(key)
    if cached_output:
        print("FOUND RESPONSE IN CACHE")
        return cached_output
    else:
        print("INVOKING LLM CALL")
        answer = ask_llm(prompt)
        # SAVING ANSWER TO REDIS FOR FUTURE
        redis_client.set(key,answer,ex=86400)
        return answer 

human_query = input("Enter query: ")
print("\nAI RESPONSE\n")
print(get_answer(human_query))