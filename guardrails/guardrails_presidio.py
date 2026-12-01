from dotenv import load_dotenv
from openai import OpenAI 
from presidio_analyzer import AnalyzerEngine

# SETUP THE ENVIRONMENT
load_dotenv()
client = OpenAI()
analyzer = AnalyzerEngine()

text = """
John Smith emailed Alice Brown.
Alice Brown told John Smith that her account was blocked.
What happened?
"""

result = analyzer.analyze(
    text=text,
    language="en",
    entities=["PERSON"]
)

# MAPPING STRATEGY
mapping = {}
for item in result:
    name = text[item.start:item.end]
    mapping.setdefault(name,f"PERSON_{len(mapping)+1}")

sanitizied_text = text

for name,pseudonym in mapping.items():
    sanitizied_text = sanitizied_text.replace(name,pseudonym)

# SEND SANITIZED OUTPUT TO LLM AS INPUT
response = client.responses.create(
    model="gpt-6-luna",
    input=f"Explain this situation: {sanitizied_text}"
)

print("\nLLM OUTPUT\n")
print(response.output_text)