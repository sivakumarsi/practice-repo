# Module 02 — Tools: giving the model hands

**Goal:** define tools, let Claude request them, execute them, and send results back.

## Concepts

A **tool** is a JSON-Schema contract you hand to the model:
```python
{"name": "calculator",
 "description": "Evaluate an arithmetic expression. Use for ANY math.",
 "input_schema": {"type": "object",
                  "properties": {"expression": {"type": "string"}},
                  "required": ["expression"],
                  "additionalProperties": False},
 "strict": True}   # guarantees input matches the schema
```
The model never runs code. It replies with `stop_reason == "tool_use"` and a block:
```python
ToolUseBlock(type="tool_use", id="toolu_01", name="calculator", input={"expression": "2+2"})
```
**You** run it and reply in a *user* message:
```python
{"role": "user", "content": [
    {"type": "tool_result", "tool_use_id": "toolu_01", "content": "4"}]}
```

### Rules that bite people
- Every `tool_use` must get a `tool_result` with the matching `tool_use_id`.
- If Claude calls several tools at once (parallel tool use), return **all** results
  in **one** user message.
- Errors are results too: `{"...", "content": "Error: ...", "is_error": True}`.
  Never crash the agent — let the model see the error and recover.
- **Descriptions are prompts.** The model chooses tools from the name + description.
  Say *when* to use the tool, not just what it does.

## Exercise — `exercise.py`
1. Write the `TOOLS` schemas for `calculator` and `word_count`.
2. Implement `run_tool(name, input)` — a dispatcher that returns a string.
3. Implement `tool_results_for(response)` — turns every `tool_use` block into a
   `tool_result` dict, marking failures with `is_error`.

```bash
pytest modules/02_tools
```

## Stretch
- Add a `get_weather(city)` tool backed by a fake dict. Ask live: "Is it warmer in
  Oslo or Rome?" and watch Claude call it twice in parallel.
- Make the calculator safe without `eval` (hint: `ast`). Why does this matter? Tool
  inputs come from a model that reads untrusted text → treat them as untrusted.
