"""Module 00 reference solution."""


def add(a, b):
    return a + b


def greet(name):
    return f"Hello, {name}!"


def join_lines(items):
    return "\n".join(items)


def total(numbers):
    result = 0
    for n in numbers:
        result += n
    return result


def size_label(n):
    if n > 100:
        return "big"
    elif n == 0:
        return "zero"
    else:
        return "small"


def make_message(role, content):
    return {"role": role, "content": content}


def roles(messages):
    result = []
    for m in messages:
        result.append(m["role"])
    return result


def only_text(blocks):
    result = []
    for b in blocks:
        if b.type == "text":
            result.append(b.text)
    return result


class Notebook:
    def __init__(self):
        self.notes = []

    def write(self, note):
        self.notes.append(note)
        return len(self.notes)


def safe_divide(a, b):
    try:
        return a / b
    except Exception as e:
        return "Error: " + str(e)
