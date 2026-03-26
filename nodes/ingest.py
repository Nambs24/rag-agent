import uuid
from datetime import datetime
from pathlib import Path

from utils.file_parser import parse_file
from services.embeddings import get_embedding
from services.llm import generate_response
from db.postgres import get_connection


# =========================
# VECTOR FORMATTER
# =========================
def format_vector(vec):
    return "[" + ",".join(map(str, vec)) + "]"


# =========================
# NODE
# =========================
def run(state):

    # -------------------------
    # 🚫 NO FILE → SKIP
    # -------------------------
    if not getattr(state, "file", None):
        state.is_new_upload = False
        return state

    try:
        file_path = state.file

        # Handle both UploadFile and string path
        if hasattr(file_path, "name"):
            file_name = file_path.name
        else:
            file_name = Path(file_path).name

        print(f"\n📂 Processing file: {file_name}")

        # -------------------------
        # 📄 PARSE FILE
        # -------------------------
        text = parse_file(file_path)

        if not text or not text.strip():
            state.summary = "⚠️ The uploaded file appears to be empty."
            state.is_new_upload = True
            return state

        # -------------------------
        # 🧠 EMBEDDING
        # -------------------------
        embedding = get_embedding(text)
        embedding_str = format_vector(embedding)

        # -------------------------
        # 💾 STORE IN DB
        # -------------------------
        conn = get_connection()
        cur = conn.cursor()

        cur.execute("""
            INSERT INTO rag (profile_id, file_name, content, embedding, date_uploaded)
            VALUES (%s, %s, %s, %s, %s)
        """, (
            str(uuid.uuid4()),
            file_name,
            text,
            embedding_str,
            datetime.now()
        ))

        conn.commit()
        cur.close()
        conn.close()

        print("✅ File stored in RAG DB")

        # -------------------------
        # ✨ SUMMARY (IMMEDIATE UX)
        # -------------------------
        summary_prompt = f"""
You are an expert assistant.

Summarize the following document in a clear, structured way:

- Who is the person (if applicable)
- Key skills / topics
- Important highlights
- Keep it concise (5–6 bullet points max)

Document:
{text[:4000]}
"""

        summary = generate_response(summary_prompt)

        # -------------------------
        # 🧠 UPDATE STATE
        # -------------------------
        state.summary = summary
        state.is_new_upload = True
        state.full_document = text

        # 🔥 IMPORTANT: clear file so it doesn't re-trigger
        state.file = None

        return state

    except Exception as e:
        print(f"[INGEST ERROR] {e}")

        state.summary = f"⚠️ Failed to process file: {str(e)}"
        state.is_new_upload = True
        state.file = None

        return state