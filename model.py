
import os
from langchain_groq import ChatGroq

def get_chat_model():
    api_key = os.getenv("GROQ_API_KEY")
    model_name = os.getenv("GROQ_MODEL")

    if not api_key:
        raise ValueError("GROQ_API_KEY missing in .env")

    if not model_name:
        raise ValueError("GROQ_MODEL missing in .env")

    return ChatGroq(
        model=model_name,
        api_key=api_key,
        temperature=0,
        max_tokens=1000
    )
