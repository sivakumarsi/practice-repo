"""Module 01 reference solution."""
from agentlab.llm import LLM


def extract_text(response) -> str:
    return "\n".join(b.text for b in response.content if b.type == "text")


class Conversation:
    def __init__(self, llm: LLM, system: str = "You are a concise, helpful tutor."):
        self.llm = llm
        self.system = system
        self.messages: list = []

    def send(self, user_text: str) -> str:
        self.messages.append({"role": "user", "content": user_text})
        response = self.llm.create(messages=self.messages, system=self.system)
        # Keep ALL blocks (incl. thinking) - the API expects them back unchanged.
        self.messages.append({"role": "assistant", "content": response.content})
        return extract_text(response)


if __name__ == "__main__":
    from agentlab.llm import RealLLM

    convo = Conversation(RealLLM())
    while (q := input("you> ").strip()) not in ("", "exit"):
        print("claude>", convo.send(q))
