# Module 01 — Your first Claude call & the stateless conversation

**Goal:** understand the one primitive every agent is built on: `POST /v1/messages`.

## Concepts (10 min read)

1. **The API is stateless.** Claude remembers nothing between calls. A "conversation"
   is just a `messages` list *you* keep and resend every time:
   ```python
   [{"role": "user", "content": "Hi"},
    {"role": "assistant", "content": [...blocks from the last response...]},
    {"role": "user", "content": "And then?"}]
   ```
2. **Responses are lists of content blocks**, not strings. Check `block.type`
   (`"text"`, `"tool_use"`, `"thinking"`, ...) before reading `block.text`.
3. **`system`** sets the role/rules. It is *not* part of `messages`.
4. **`stop_reason`** tells you *why* the model stopped: `end_turn` (done),
   `max_tokens` (cut off), `tool_use` (wants a tool — Module 02), `refusal`.
5. **Append the whole `response.content`** back to history, not just the text.
   Modern models emit `thinking` blocks that must be passed back unchanged.

## Exercise — `exercise.py`

Implement:
- `extract_text(response) -> str` — join all text blocks.
- `class Conversation` — keeps history; `send(user_text) -> str` calls the LLM
  with the full history + system prompt, appends the assistant turn, returns text.

Run the tests (offline, no API key needed):
```bash
pytest modules/01_first_call
```

## Try it live (needs `ANTHROPIC_API_KEY`)
```bash
python modules/01_first_call/exercise.py
```

## Stretch
- Print `response.usage` after each turn. Watch input tokens grow — this is *why*
  context management (Module 05) matters.
- Ask "what did I say first?" after 3 turns, then try again with a Conversation
  that *doesn't* resend history. Feel the statelessness.
