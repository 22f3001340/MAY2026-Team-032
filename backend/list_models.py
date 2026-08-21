import google.generativeai as genai
import os
from config import settings

genai.configure(api_key=settings.gemini_api_key or os.getenv("GEMINI_API_KEY", "dummy_key"))

print("Available models:")
for m in genai.list_models():
    if 'generateContent' in m.supported_generation_methods:
        print(m.name)
