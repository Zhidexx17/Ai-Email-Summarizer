import os
from datetime import datetime
from dotenv import load_dotenv

# Import both libraries (User can switch via .env)
from groq import Groq
import google.generativeai as genai

load_dotenv()

# AI Configuration
AI_PROVIDER = os.getenv("AI_PROVIDER", "groq").lower()
GROQ_KEY = os.getenv("GROQ_API_KEY")
GEMINI_KEY = os.getenv("GEMINI_API_KEY")

def ask_ai(text_data):
    """
    Public Version: Works with Groq or Gemini based on .env
    Prompt language: English
    """
    
    # Current Date for context
    today = datetime.now().strftime('%d %B %Y')

    # --- GENERIC SYSTEM PROMPT ---
    prompt_system = "You are an efficient personal assistant. Your task is to extract key information from emails."

    prompt_user = f"""
    Summarize these emails into a concise list.
    
    INSTRUCTIONS:
    1. Filter out spam or promotional emails if any slipped through.
    2. Focus on ACTION ITEMS, DEADLINES, and IMPORTANT NOTIFICATIONS.
    
    EXTRACTION FOCUS:
    1. 📅 **DEADLINE:** Find specific dates/times.
    2. 🔗 **LINKS:** Extract meeting links or forms (bit.ly, zoom, etc).
    3. ⚠️ **ACTION:** What does the user need to do?
    
    OUTPUT FORMAT (Per Email):
    
    [NO]. [EMAIL SUBJECT]
       📝 **Summary:** (1 sentence)
       🎯 **Action:** (What to do?)
       📅 **Deadline:** (Date/Time or "-")
       🔗 **Link:** (URL or "-")
       ⚠️ **Status:** (URGENT / INFO / SPAM)

    --------------------------------------------------
    EMAIL DATA (Date: {today}):
    {text_data}
    """

    # --- LOGIC TO CHOOSE PROVIDER ---
    if AI_PROVIDER == "gemini":
        if not GEMINI_KEY: return "Error: GEMINI_API_KEY is missing."
        try:
            genai.configure(api_key=GEMINI_KEY)
            model = genai.GenerativeModel('gemini-1.5-flash')
            full_prompt = f"{prompt_system}\n\nDATA:\n{prompt_user}"
            response = model.generate_content(full_prompt)
            return response.text
        except Exception as e:
            return f"Gemini Error: {e}"

    elif AI_PROVIDER == "groq":
        if not GROQ_KEY: return "Error: GROQ_API_KEY is missing."
        try:
            client = Groq(api_key=GROQ_KEY)
            chat = client.chat.completions.create(
                messages=[
                    {"role": "system", "content": prompt_system},
                    {"role": "user", "content": prompt_user}
                ],
                model="llama-3.3-70b-versatile",
            )
            return chat.choices[0].message.content
        except Exception as e:
            return f"Groq Error: {e}"
            
    else:
        return "Error: Invalid AI_PROVIDER in .env"