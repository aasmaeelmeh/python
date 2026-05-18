import os
from dotenv import load_dotenv
load_dotenv()
key = os.getenv("GEMINI_API_KEY")
print(f"Key loaded: {key[:5]}..." if key else "Error: Key not found!")