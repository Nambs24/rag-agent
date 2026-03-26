from graph.graph import build_graph
from state import AgentState

class AgentSession:
    def __init__(self):
        self.graph = build_graph()
        self.state = AgentState()

    def ask(self, user_input, file=None):
        self.state.user_input = user_input
        self.state.file = file

        self.state = AgentState(**self.graph.invoke(self.state))

        return self.state.response