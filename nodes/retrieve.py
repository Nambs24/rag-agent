from services.retriever import retrieve_similar

def run(state):
    docs = retrieve_similar(state.user_input)
    state.retrieved_docs = docs
    return state