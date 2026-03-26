from fastapi import FastAPI, UploadFile, File
from agent_runner import AgentSession

app = FastAPI()

# ---------------- GLOBAL SESSION ----------------
agent = AgentSession()


# =========================
# 💬 CHAT (RAG QA)
# =========================
@app.post("/run")
def run(payload: dict):

    user_input = payload.get("query", "")

    response = agent.ask(user_input)

    return {
        "response": response
    }


# =========================
# 📂 FILE INGEST (RAG)
# =========================
@app.post("/ingest/file")
async def ingest_file(file: UploadFile = File(...)):

    # Save temp file
    file_bytes = await file.read()
    file_path = f"temp_{file.filename}"

    with open(file_path, "wb") as f:
        f.write(file_bytes)

    # 🔥 Trigger ingestion via agent
    response = agent.ask(
        user_input=f"process this file {file.filename}",
        file=file_path
    )

    return {
        "response": response
    }