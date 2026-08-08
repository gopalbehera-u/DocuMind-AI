import os
import google.generativeai as genai
from dotenv import load_dotenv

load_dotenv()

genai.configure(api_key=os.getenv("GEMINI_API_KEY"))

model = genai.GenerativeModel("gemini-3.5-flash")


def generate_summary(text):

    prompt = f"""
    You are an AI document assistant.

    Summarize the following document in clear bullet points.

    Document:
    {text}
    """

    response = model.generate_content(prompt)

    return response.text


def ask_document(context, question):

    prompt = f"""
You are an AI document assistant.

Answer ONLY from the given context.

If the answer is not available, say:
"I couldn't find that information in the document."

Context:
{context}

Question:
{question}
"""

    response = model.generate_content(prompt)

    return response.text