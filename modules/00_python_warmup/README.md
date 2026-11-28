# Module 00 — Python warm-up (just what this course needs)

Do this first if Python feels shaky. Each exercise in `exercise.py` is tiny and
teaches one idea you'll use constantly in agent code. Work through them **in order**:

```bash
python3 -m pytest modules/00_python_warmup -x
```
`-x` stops at the first failing test, so you fix one thing at a time.

## The 8 ideas

### 1. Functions: input → output
```python
def double(n):
    return n * 2        # `return` hands the result back

double(4)               # → 8
```
Indentation (4 spaces) marks what's *inside* the function.

### 2. Strings
```python
name = "Sam"
greeting = f"Hello, {name}!"     # f-string: puts values inside text → "Hello, Sam!"
"a b c".split()                  # → ["a", "b", "c"]
"-".join(["a", "b"])             # → "a-b"
"\n"                             # a "new line" character
```

### 3. Lists and `for` loops
```python
nums = [3, 1, 2]
nums.append(5)          # add to the end → [3, 1, 2, 5]
len(nums)               # → 4
nums[0]                 # first item → 3 ;  nums[-1] → last item → 5

for n in nums:          # do something with each item
    print(n)
```

### 4. `if` — making decisions
```python
if n > 2:
    print("big")
elif n == 2:            # == compares; = assigns
    print("two")
else:
    print("small")
```

### 5. Dictionaries — labelled data (this is what API messages are!)
```python
msg = {"role": "user", "content": "Hi"}
msg["role"]             # → "user"
msg["content"] = "Hello"   # change a value
msg.get("missing", "default")  # safe lookup → "default"
```

### 6. Objects and the dot `.`
Some values carry named fields you read with a dot. Claude's response blocks work this way:
```python
block.type              # → "text"
block.text              # → "Hello"
```
Rule of thumb: **dicts use `["key"]`, objects use `.field`.** The course uses both.

### 7. Building a list from another list
```python
words = []
for w in ["hi", "", "there"]:
    if w != "":
        words.append(w.upper())
# words → ["HI", "THERE"]

# same thing in one line (a "list comprehension") — optional, you'll see it in solutions:
words = [w.upper() for w in ["hi", "", "there"] if w != ""]
```

### 8. Classes — a function bundle that remembers things
```python
class Counter:
    def __init__(self):       # runs when you create one
        self.count = 0        # `self.` = "this object's own" variable

    def add(self):
        self.count += 1
        return self.count

c = Counter()
c.add()   # → 1
c.add()   # → 2   (it remembered!)
```
Module 01's `Conversation` is exactly this: a class that remembers the message list.

### Bonus: errors
```python
try:
    risky()
except Exception as e:      # catch the error instead of crashing
    print(f"Error: {e}")
```
Agents use this so one broken tool doesn't crash everything (Module 02).

## Tips
- Read the error's **last line** first — it says what went wrong.
- `print(...)` anything you're unsure about. Run a file with `python3 file.py`.
- Experiment in the interactive shell: type `python3`, try lines, `exit()` to leave.
