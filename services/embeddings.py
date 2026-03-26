import os
from dotenv import load_dotenv
import google.generativeai as genai

# Load environment variables
load_dotenv()

# Configure Gemini API
genai.configure(api_key=os.getenv("GEMINI_API_KEY"))

# Get embedding model from .env
EMBEDDING_MODEL = os.getenv("EMBEDDING_MODEL", "gemini-embedding-001")


def get_embedding(text: str):
    """
    Generates embedding for given text using Gemini embedding model.
    """

    if not text or not text.strip():
        return None

    try:
        response = genai.embed_content(
            model=EMBEDDING_MODEL,   # ✅ Correct model name
            content=text,
            task_type="retrieval_document"  # improves RAG quality
        )

        return response["embedding"]

    except Exception as e:
        print(f"[Embedding Error]: {e}")
        return None