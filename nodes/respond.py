from services.llm import generate_response


def run(state):
    # ✅ CASE 1: New file uploaded → return summary
    if getattr(state, "is_new_upload", False):
        response = f"""
I've gone through your document. Here's a quick summary:

{state.summary}

You can now ask me anything specific about it 👍
"""

        state.response = response.strip()

        # Add to chat history
        state.chat_history.append("User uploaded a document.")
        state.chat_history.append(f"Assistant: {state.response}")

        return state

    # ✅ CASE 2: No document uploaded yet
    if not state.retrieved_docs:
        state.response = "Please upload a document first so I can help you with it."
        return state

    # ✅ CASE 3: Normal Q&A
    context = "\n".join(state.retrieved_docs)
    history = "\n".join(state.chat_history)

    prompt = f"""
You are a helpful AI assistant talking to a human user.

Conversation history:
{history}

Relevant parts of the document:
{context}

User question:
{state.user_input}

Instructions:
- Answer ONLY based on the document
- Be conversational and human-like
- Be precise and to the point
- If the answer is not in the document, say: "I couldn't find that in the document."

Answer:
"""

    response = generate_response(prompt)

    # ✅ Update state
    state.response = response.strip()

    state.chat_history.append(f"User: {state.user_input}")
    state.chat_history.append(f"Assistant: {state.response}")

    return state