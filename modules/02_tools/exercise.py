"""Module 02 exercise."""
import ast
import operator

# TODO 1: fill in both schemas. Use strict mode + additionalProperties False.
TOOLS: list[dict] = [
    # {"name": "calculator", ...},   input: {"expression": str}
    # {"name": "word_count", ...},   input: {"text": str}
]

_OPS = {ast.Add: operator.add, ast.Sub: operator.sub, ast.Mult: operator.mul,
        ast.Div: operator.truediv, ast.Pow: operator.pow, ast.USub: operator.neg,
        ast.Mod: operator.mod}


def safe_eval(expr: str) -> float:
    """Evaluate +-*/%** arithmetic WITHOUT eval(). Provided for you."""
    def ev(node):
        if isinstance(node, ast.Expression):
            return ev(node.body)
        if isinstance(node, ast.Constant) and isinstance(node.value, (int, float)):
            return node.value
        if isinstance(node, ast.BinOp) and type(node.op) in _OPS:
            return _OPS[type(node.op)](ev(node.left), ev(node.right))
        if isinstance(node, ast.UnaryOp) and type(node.op) in _OPS:
            return _OPS[type(node.op)](ev(node.operand))
        raise ValueError(f"unsupported expression: {expr!r}")
    return ev(ast.parse(expr, mode="eval"))


def run_tool(name: str, input: dict) -> str:
    """TODO 2: dispatch to the right implementation and return a STRING.
    - calculator -> str(safe_eval(input["expression"]))
    - word_count -> str(number of whitespace-separated words)
    - unknown name -> raise ValueError
    """
    raise NotImplementedError("TODO")


def tool_results_for(response) -> list[dict]:
    """TODO 3: for every tool_use block in response.content, return
    {"type": "tool_result", "tool_use_id": block.id, "content": <result>}
    If run_tool raises, content = f"Error: {e}" and add "is_error": True.
    """
    raise NotImplementedError("TODO")
