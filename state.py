from typing import List, Optional
from pydantic import BaseModel, Field


class AgentState(BaseModel):
    # ✅ User input
    user_input: str = ""

    # ✅ File upload
    file: Optional[object] = None

    # ✅ Retrieval
    retrieved_docs: List[str] = Field(default_factory=list)

    # ✅ Output
    response: str = ""

    # ✅ Conversation memory
    chat_history: List[str] = Field(default_factory=list)

    # ✅ NEW: Upload handling
    is_new_upload: bool = False
    summary: str = ""

    # ✅ NEW: Store full document (optional but useful)
    full_document: str = ""