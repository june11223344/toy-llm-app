import os
import google.generativeai as genai
from dotenv import load_dotenv

load_dotenv()
genai.configure(api_key=os.getenv("GOOGLE_API_KEY"))

model = genai.GenerativeModel("models/gemini-2.5-flash")

def explain(answer, correct_answer, question, lesson_title):
    try:
        prompt = f"""
You are a friendly and encouraging Spanish language tutor.
A student is working on a lesson titled "{lesson_title}".

The student was asked the following question:
"{question}"

The student answered: "{answer}"
The correct answer is: "{correct_answer}"

You always have to explain in English.

Explain briefly and clearly why the student's answer was incorrect and why the correct answer is right. Be encouraging and positive.
"""
        response = model.generate_content(prompt)
        return response.text
    except Exception as e:
        return f"Could not generate explanation: {str(e)}"
