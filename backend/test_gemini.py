import google.generativeai as genai
import os

genai.configure(api_key=os.getenv("GEMINI_API_KEY"))

try:
    model = genai.GenerativeModel("gemini-1.5-flash")
    print("1.5-flash created")
    response = model.generate_content("hello")
    print("1.5-flash generated:", response.text)
except Exception as e:
    print("1.5-flash error:", e)

try:
    model = genai.GenerativeModel("models/gemini-1.5-flash")
    print("models/1.5-flash created")
    response = model.generate_content("hello")
    print("models/1.5-flash generated:", response.text)
except Exception as e:
    print("models/1.5-flash error:", e)

try:
    model = genai.GenerativeModel("gemini-pro")
    print("gemini-pro created")
    response = model.generate_content("hello")
    print("gemini-pro generated:", response.text)
except Exception as e:
    print("gemini-pro error:", e)
