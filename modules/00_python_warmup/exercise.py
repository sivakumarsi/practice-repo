"""Module 00: Python warm-up. Replace each `raise NotImplementedError` with code.
Do them in order. Each one is 1-5 lines."""


# 1. Functions
def add(a, b):
    """Return a + b.   add(2, 3) -> 5"""
    raise NotImplementedError("TODO")


# 2. Strings
def greet(name):
    """Return "Hello, <name>!" using an f-string.   greet("Sam") -> "Hello, Sam!" """
    raise NotImplementedError("TODO")


def join_lines(items):
    """Join a list of strings with new lines.   ["a", "b"] -> "a\\nb"
    Hint: "\\n".join(...)"""
    raise NotImplementedError("TODO")


# 3. Lists and loops
def total(numbers):
    """Add up a list of numbers WITH A FOR LOOP (no sum()).   [1, 2, 3] -> 6"""
    raise NotImplementedError("TODO")


# 4. if
def size_label(n):
    """Return "big" if n > 100, "zero" if n == 0, otherwise "small"."""
    raise NotImplementedError("TODO")


# 5. Dictionaries
def make_message(role, content):
    """Return a dict {"role": role, "content": content}.
    This is EXACTLY the shape of a Claude API message."""
    raise NotImplementedError("TODO")


def roles(messages):
    """Given a list of message dicts, return a list of their "role" values.
    [{"role": "user", ...}, {"role": "assistant", ...}] -> ["user", "assistant"]"""
    raise NotImplementedError("TODO")


# 6 + 7. Objects with dot access, filtering a list
def only_text(blocks):
    """`blocks` is a list of objects with `.type` and `.text`.
    Return a list of the .text of blocks whose .type == "text" (skip others).
    This is 90% of Module 01's extract_text!"""
    raise NotImplementedError("TODO")


# 8. Classes
class Notebook:
    """Remembers notes.
        nb = Notebook()
        nb.write("hi")      -> returns 1  (number of notes so far)
        nb.write("there")   -> returns 2
        nb.notes            -> ["hi", "there"]
    """

    def __init__(self):
        raise NotImplementedError("TODO: create self.notes as an empty list")

    def write(self, note):
        raise NotImplementedError("TODO: append the note, return how many notes")


# Bonus: errors
def safe_divide(a, b):
    """Return a / b. If that raises an error, return the text "Error: " + str(error)
    instead of crashing.   safe_divide(1, 0) -> "Error: division by zero" """
    raise NotImplementedError("TODO")
