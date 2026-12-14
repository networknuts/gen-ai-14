from openai import OpenAI 
from dotenv import load_dotenv

# SETUP THE ENVIRONMENT
load_dotenv()
client = OpenAI()

def transcribe(audio_file):
    with open(audio_file,"rb") as audio_file_path:
        response = client.audio.transcriptions.create(
            model="gpt-transcribe",
            file=audio_file_path
        )
        return response.text 

audio_file = "audio_chunk_0.wav"
text = transcribe(audio_file)

f = open("raw_meeting_text.txt","w")
f.write(text)
f.close()