import google.generativeai as genai

def search_library_catalog(query: str, db: "Session") -> str:
    return "Test"

try:
    model = genai.GenerativeModel(model_name='gemini-1.5-flash', tools=[search_library_catalog])
    print("Success")
except Exception as e:
    print("Error:", e)
