import numpy as np

from db.postgres import get_connection
from services.embeddings import get_embedding
from utils.chunker import chunk_text


def cosine_similarity(a, b):
    a = np.array(a)
    b = np.array(b)
    return np.dot(a, b) / (np.linalg.norm(a) * np.linalg.norm(b))


def get_latest_document():
    """
    Fetch the most recently uploaded document
    """
    conn = get_connection()
    cur = conn.cursor()

    cur.execute("""
        SELECT content
        FROM rag
        ORDER BY date_uploaded DESC
        LIMIT 1;
    """)

    result = cur.fetchone()

    cur.close()
    conn.close()

    return result[0] if result else None


def retrieve_similar(query, top_k=5):
    """
    Perform in-memory retrieval over the latest document
    """

    # ✅ Step 1: Get latest document
    document = get_latest_document()

    if not document:
        return []

    # ✅ Step 2: Chunk document
    chunks = chunk_text(document, chunk_size=500, overlap=100)

    # ✅ Step 3: Embed query
    query_embedding = get_embedding(query)

    if query_embedding is None:
        return []

    # ✅ Step 4: Embed chunks + score
    scored_chunks = []

    for chunk in chunks:
        chunk_embedding = get_embedding(chunk)

        if chunk_embedding is None:
            continue

        score = cosine_similarity(query_embedding, chunk_embedding)
        scored_chunks.append((chunk, score))

    # ✅ Step 5: Sort by similarity
    scored_chunks.sort(key=lambda x: x[1], reverse=True)

    # ✅ Step 6: Return top_k chunks
    top_chunks = [chunk for chunk, _ in scored_chunks[:top_k]]

    return top_chunks