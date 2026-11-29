
import os
from dotenv import load_dotenv
from google import genai

# Load the API key from the .env file
load_dotenv()

api_key = os.getenv("GEMINI_API_KEY")

if not api_key:
    raise RuntimeError(
        "GEMINI_API_KEY is missing. Please check your .env file."
    )

# Connect to Gemini
client = genai.Client(api_key=api_key)

# Send a small test request
response = client.models.generate_content(
    model="gemini-3.5-flash-lite",
    contents="Reply with exactly: Gemini connection successful."
)

print("Gemini response:")
print(response.text)

client.close()
