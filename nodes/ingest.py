import uuid
from datetime import datetime

from utils.file_parser import parse_file
from services.embeddings import get_embedding
from services.llm import generate_response
from db.postgres import get_connection


def format_vector(vec):
    return "[" + ",".join(map(str, vec)) + "]"


def run(state):
    # If no file uploaded → skip ingest
    if not state.file:
        state.is_new_upload = False
        return state

    # ✅ Parse full document
    text = parse_file(state.file)

    if not text or not text.strip():
        state.summary = "The uploaded file appears to be empty."
        state.is_new_upload = True
        return state

    # ✅ Generate ONE embedding for full document
    embedding = get_embedding(text)
    embedding_str = format_vector(embedding)

    # ✅ Store ONE row in DB
    conn = get_connection()
    cur = conn.cursor()

    cur.execute("""
        INSERT INTO rag (profile_id, file_name, content, embedding, date_uploaded)
        VALUES (%s, %s, %s, %s, %s)
    """, (
        str(uuid.uuid4()),
        state.file.name,
        text,
        embedding_str,
        datetime.now()
    ))

    conn.commit()
    cur.close()
    conn.close()

    # ✅ Generate summary immediately
    summary_prompt = f"""
You are a helpful assistant.

Summarize the following document clearly and concisely in 5-6 sentences:

{text[:4000]}
"""

    summary = generate_response(summary_prompt)

    # ✅ Update state
    state.summary = summary
    state.is_new_upload = True
    state.full_document = text  # store for later use

    return state