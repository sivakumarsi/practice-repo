"""Module 01 exercise. Replace every `raise NotImplementedError` with code."""
from agentlab.llm import LLM


def extract_text(response) -> str:
    """Return all text blocks in `response.content`, joined with "\n".

    Ignore non-text blocks (thinking, tool_use, ...).
    """
    raise NotImplementedError("TODO")


class Conversation:
    def __init__(self, llm: LLM, system: str = "You are a concise, helpful tutor."):
        self.llm = llm
        self.system = system
        self.messages: list = []

    def send(self, user_text: str) -> str:
        """1. append the user message
        2. call self.llm.create(messages=..., system=...)
        3. append {"role": "assistant", "content": response.content}
        4. return the text
        """
        raise NotImplementedError("TODO")


if __name__ == "__main__":
    from agentlab.llm import RealLLM

    convo = Conversation(RealLLM())
    while (q := input("you> ").strip()) not in ("", "exit"):
        print("claude>", convo.send(q))
