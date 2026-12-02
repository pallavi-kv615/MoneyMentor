
from google import genai
from config import GEMINI_API_KEY

def get_ai_response(prompt):
    """Generate a response using Gemini AI."""

    if not GEMINI_API_KEY:
        return "Gemini API key is missing. Please configure your .env file."

    try:
        client = genai.Client(api_key=GEMINI_API_KEY)

        response = client.models.generate_content(
            model="gemini-3.5-flash-lite",
            contents=prompt
        )

        return response.text

    except Exception as e:
        return f"AI service error: {str(e)}"
