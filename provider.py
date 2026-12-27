from collections import deque
from typing import Protocol


class TextProvider(Protocol):
    def generate(self, prompt: str) -> str: ...


class MockLLM:
    """Finite queue for a single scenario. No network, credentials or DB."""

    def __init__(self, *responses):
        self.responses = deque(responses)
        self.prompts = []

    def generate(self, prompt):
        self.prompts.append(prompt)
        if not self.responses:
            raise AssertionError("Unexpected provider call")
        value = self.responses.popleft()
        if isinstance(value, Exception):
            raise value
        return value


def configured(provider, mode):
    if provider == "disabled":
        return lambda: None
    if provider != "mock":
        raise ValueError("Choose disabled or mock")
    # Synthetic fixed response. No reference labels are read here.
    text = '{"category":"other","priority":"medium","summary":"Потрібне уточнення наслідків."}'
    if mode == "agent":
        return lambda: MockLLM(
            '{"action":"lookup_card","card_id":"C-OTHER"}',
            '{"action":"finish","suggestion":' + text + "}",
        )
    return lambda: MockLLM(text)
