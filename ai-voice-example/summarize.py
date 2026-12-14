from openai import OpenAI 
from dotenv import load_dotenv

# SETUP THE ENVIRONMENT
load_dotenv()
client = OpenAI()

SYSTEM_PROMPT = """
You are an AI meeting notes assistant.
You will receive raw meeting transcript which may contain
filler words, interruptions and other common speech to text problems.

Please convert these into a professional summary that can be shared
with relevant stakeholders.

Do not invent any information.
"""

def summarize(raw_meeting_file):
    response = client.responses.create(
        model="gpt-5.4-mini",
        instructions=SYSTEM_PROMPT,
        input=raw_meeting_file
    )
    return response.output_text

f = open("raw_meeting_text.txt","r")
raw_meeting_file = f.read()
f.close()

meeting_summary = summarize(raw_meeting_file)

f = open("professional_meeting_notes.txt","w")
f.write(meeting_summary)
f.close()