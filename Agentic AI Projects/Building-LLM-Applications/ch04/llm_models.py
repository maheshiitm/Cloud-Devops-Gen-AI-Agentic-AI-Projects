
import os
from dotenv import load_dotenv
from langchain_openai import ChatOpenAI

# Load environment variables
load_dotenv()

def get_llm():
    # Read API key securely from environment
    openai_api_key = os.getenv("OPENAI_API_KEY")

    if not openai_api_key:
        raise ValueError("OPENAI_API_KEY is missing. Check your .env file.")

    return ChatOpenAI(
        api_key=openai_api_key,
        model="gpt-5-nano"
    )

