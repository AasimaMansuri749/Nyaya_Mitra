# Python Interview Question Bank
### Built from the *CodeWithNishchal Python Notes* (Chapters 1–18) + extra questions

**How to use this document**

- Questions follow the same chapter order as your notes.
- 🟢 = Basic (freshers must know) · 🟡 = Intermediate · 🔴 = Advanced
- ➕ = **Extra question that is NOT in your notes** but is commonly asked.
- Every answer is written the way you should *speak* it in an interview: first a one-line definition, then a short explanation, then an example if needed.

## How to answer in an interview (read this first)

1. **Definition first (1 line).** "A decorator is a function that takes a function and returns a modified function."
2. **Why / when it is used (1 line).** "It is used to add logging, caching, or authentication without changing the original code."
3. **Tiny example (3–6 lines).** Interviewers love to see you can write it.
4. **Mention a pitfall or trade-off.** This is what separates a strong answer from an average one. Example: "...but we should use `functools.wraps` so the function name and docstring are not lost."
5. **If you don't know:** say what you *do* know, then "I haven't used it in a project, but my understanding is...". Never bluff.
6. **Compare when asked "difference":** use the pattern "X is ..., whereas Y is ...". Give 2–3 points, not 10.

---

# Chapter 1 — Introduction to Python

**Q1. 🟢 Who created Python and why is it called Python?**
**Answer:** Python was created by Guido van Rossum, started in the late 1980s and first released in 1991. The name does not come from the snake; it comes from the British comedy show *Monty Python's Flying Circus*. The goal was a language that is simple, readable and lets programmers focus on the problem rather than on syntax.

**Q2. 🟢 What is Python? What are its main features?**
**Answer:** Python is a high-level, general-purpose, interpreted, dynamically typed, object-oriented programming language. Main features: easy readable syntax, huge standard library and third-party ecosystem, cross-platform, open source, supports multiple paradigms (procedural, OOP, functional). It is used in web development, automation, data science, AI/ML, testing and scripting.

**Q3. 🟢 Is Python compiled or interpreted?**
**Answer:** Both, in a way. Python source code is first **compiled to bytecode** (`.pyc` files in `__pycache__`), and then the **Python Virtual Machine (PVM)** interprets that bytecode. So we call it an interpreted language, but strictly the language itself is neither; it depends on the implementation (CPython compiles to bytecode, PyPy uses a JIT).
```
Source code (.py) → Bytecode (.pyc) → Python Virtual Machine → Output
```

**Q4. 🟢 Difference between a compiler and an interpreter?**
**Answer:** A compiler translates the whole program into machine code before running (C, C++, Go, Rust); errors are found before execution and the program is usually faster. An interpreter translates and runs code line by line / more directly (Python, JavaScript, Ruby); errors can appear at runtime and it is usually slower.

**Q5. 🟢 What does "dynamically typed" mean?**
**Answer:** We don't declare the type of a variable; the type belongs to the *object*, not the variable name, and it is checked at runtime. So `x = 10` followed by `x = "hello"` is valid. The trade-off is that type errors show up only when that line runs, which is why we use type hints and tools like `mypy`.

**Q6. 🟢 Python 2 vs Python 3 — which should we use?**
**Answer:** Always Python 3; Python 2 is end-of-life since 2020. Key differences: `print` is a function in 3 (`print("hi")`), `/` always gives float in 3, strings are Unicode by default in 3, `range()` is lazy in 3.

**Q7. ➕🟡 What is CPython? Name other implementations.**
**Answer:** CPython is the standard/reference implementation written in C, and the one you download from python.org. Others: PyPy (faster with a JIT compiler), Jython (runs on the JVM), IronPython (.NET), MicroPython (microcontrollers).

**Q8. ➕🟡 What is a `.pyc` file?**
**Answer:** It is the cached compiled bytecode of a module, stored in `__pycache__`. Python creates it on import so that next time it can skip the compile step and start faster. It does not make the program *run* faster, only *load* faster.

**Q9. ➕🟡 Why is Python slower than C/Java, and how do you deal with it?**
**Answer:** Because it is interpreted, dynamically typed (type checks at runtime) and has the GIL for threads. In practice we deal with it by using efficient algorithms and built-ins, libraries written in C (NumPy, pandas), caching (`lru_cache`), multiprocessing for CPU-bound work, asyncio for I/O-bound work, or moving the hot path to Cython/C.

**Q10. 🟢 What is the Python REPL and when do you use it?**
**Answer:** REPL = Read, Evaluate, Print, Loop. It's the interactive prompt (`>>>`) opened by typing `python`. I use it for quick experiments — testing a small calculation, checking syntax or trying a function — but not for real programs because code isn't saved.

---

# Chapter 2 — Environment Setup

**Q11. 🟢 What is a virtual environment and why is it needed?**
**Answer:** A virtual environment is an isolated Python environment for one project, with its own set of installed packages. It's needed because Project A may need `requests==2.25` and Project B `requests==2.32`; installing both globally would conflict. It also keeps the system Python clean and makes projects reproducible.
```bash
python -m venv venv
venv\Scripts\activate        # Windows
source venv/bin/activate     # macOS/Linux
```

**Q12. 🟢 What is `pip`? Why `python -m pip` instead of just `pip`?**
**Answer:** `pip` is Python's package installer; it installs packages from PyPI. `python -m pip` guarantees pip belongs to the *same interpreter* you are running — important when several Python versions are installed, otherwise packages may land in the wrong Python.

**Q13. 🟢 What is `requirements.txt`? How do you create and use it?**
**Answer:** It lists the packages (and versions) a project depends on, so anyone can install the same set with one command.
```bash
python -m pip freeze > requirements.txt     # create
python -m pip install -r requirements.txt   # install
```

**Q14. ➕🟡 `pip freeze` vs writing requirements by hand — what's the downside of freeze?**
**Answer:** `freeze` dumps *every* installed package including sub-dependencies, so the file gets noisy and hard to maintain. Better practice is to list only direct dependencies (or use tools like `pip-tools`, Poetry or `uv` that lock versions separately).

**Q15. ➕🟡 `venv` vs `conda` vs Poetry/pipenv?**
**Answer:** `venv` is built-in and only isolates Python packages. `conda` can also manage non-Python dependencies and even the Python version (popular in data science). Poetry/pipenv add dependency resolution and lock files on top of virtual environments.

**Q16. ➕🟢 Why shouldn't you name your file `random.py` or `math.py`?**
**Answer:** Python searches the current directory first on import, so your file would *shadow* the standard-library module and `import random` would load your file, causing confusing errors. Use names like `number_game.py`.

**Q17. ➕🟢 What does "Add python.exe to PATH" do during installation?**
**Answer:** It lets you run `python` and `pip` from any terminal. Without it, you get "python is not recognized" and must use the full path or the `py` launcher.

---

# Chapter 3 — Python Syntax Basics

**Q18. 🟢 Why is indentation important in Python?**
**Answer:** Python uses indentation instead of `{}` to define blocks. It is part of the syntax — wrong indentation gives `IndentationError`. The convention (PEP 8) is 4 spaces, and never mix tabs and spaces.

**Q19. 🟢 How do you write comments in Python? Is a triple-quoted string a comment?**
**Answer:** Single-line comments start with `#`. Python has no real multi-line comment; triple quotes create a *string*, which is just ignored if not assigned. When a triple-quoted string is the first statement in a function/class/module, it becomes a **docstring**, accessible through `__doc__`.

**Q20. 🟢 What is a variable? Are Python variables boxes?**
**Answer:** A variable is a *name that refers to an object* in memory. It is better to think of it as a label/name tag rather than a box. `x = 10` makes the name `x` point to the int object 10; `x = 20` makes `x` point to a different object.

**Q21. 🟢 Naming rules and conventions for variables?**
**Answer:** Can contain letters, digits, underscore; cannot start with a digit; no spaces or hyphens; cannot be a keyword; case-sensitive. Convention: `snake_case` for variables/functions, `PascalCase` for classes, `UPPER_CASE` for constants.

**Q22. 🟢 What are keywords? How can you list them?**
**Answer:** Reserved words with special meaning (`if`, `for`, `class`, `def`, `True`, `None`...), which can't be used as identifiers.
```python
import keyword
print(keyword.kwlist)
print(keyword.iskeyword("class"))   # True
```

**Q23. 🟢 What does `input()` return? How do you take an integer?**
**Answer:** Always a **string**, even if the user types digits. So `"10" + "20"` gives `"1020"`. Convert with `int()` or `float()`:
```python
age = int(input("Enter age: "))
```
And handle bad input with `try/except ValueError`.

**Q24. 🟢 What are `sep` and `end` in `print()`?**
**Answer:** `sep` is the separator between multiple values (default space); `end` is what's printed at the end (default newline).
```python
print("A", "B", "C", sep="-", end="!")   # A-B-C!
```

**Q25. 🟢 Multiple assignment and swapping variables?**
**Answer:** Python supports `a, b, c = 10, 20, 30` and `x = y = z = 100`. Swapping needs no temp variable: `a, b = b, a` (tuple packing/unpacking).

**Q26. 🟡 What is the difference between SyntaxError and runtime errors?**
**Answer:** A `SyntaxError` is detected when Python *parses* the file, before any code runs (missing colon, unclosed bracket). Runtime errors (exceptions) like `ValueError`, `NameError`, `ZeroDivisionError` happen while the program is executing.

**Q27. ➕🟢 What is PEP 8?**
**Answer:** Python's official style guide: 4-space indentation, max ~79 characters per line, snake_case names, spaces around operators, two blank lines between top-level functions, etc. Tools like `flake8`, `black`, `ruff` enforce it.

**Q28. ➕🟢 What is the difference between `=` and `==`?**
**Answer:** `=` is assignment (binds a name to a value); `==` is comparison (checks value equality and returns True/False).

---

# Chapter 4 — Data Types

**Q29. 🟢 What are the built-in data types in Python?**
**Answer:** Numeric: `int`, `float`, `complex`. Text: `str`. Boolean: `bool`. None: `NoneType`. Sequences: `list`, `tuple`, `range`. Mapping: `dict`. Sets: `set`, `frozenset`. Binary: `bytes`, `bytearray`.

**Q30. 🟢 Difference between `int`, `float` and `complex`?**
**Answer:** `int` = whole numbers of unlimited size (`21`); `float` = decimal numbers (`99.5`); `complex` = real + imaginary part written with `j` (`3 + 4j`), with `.real` and `.imag` attributes. Note `10` is int but `10.0` is float.

**Q31. 🟢 What is the difference between mutable and immutable types? Give examples.**
**Answer:** Mutable objects can be changed in place after creation; immutable ones cannot. Immutable: `int, float, complex, str, bool, tuple, frozenset, NoneType`. Mutable: `list, dict, set`. When you "change" an immutable value, Python actually creates a *new* object and re-points the name.
```python
name = "Ravi"
name[0] = "K"      # TypeError: 'str' object does not support item assignment
```

**Q32. 🟢 What is the difference between `None`, `0`, `""` and `False`?**
**Answer:** All four are *falsy* but they mean different things: `0` is a number, `""` is an empty string, `False` is a boolean, and `None` means "no value" (its own type, `NoneType`). We compare with `None` using `is`: `if x is None`.

**Q33. 🟢 How does type conversion work? What happens with `int("10.5")`?**
**Answer:** Use constructors like `int()`, `float()`, `str()`, `bool()`, `complex()`. `int("10.5")` raises `ValueError` because the string is not a valid integer literal — convert in two steps: `int(float("10.5"))`.

**Q34. 🟢 `type()` vs `isinstance()` — which is better?**
**Answer:** `type(x)` returns the exact class; `isinstance(x, cls)` checks if `x` is an instance of `cls` *or any subclass*. `isinstance` is preferred because it respects inheritance.
```python
isinstance(True, int)    # True  (bool is a subclass of int)
type(True) == int        # False
```

**Q35. ➕🟡 Why does `0.1 + 0.2 == 0.3` give False?**
**Answer:** Floats are stored in binary (IEEE-754) and some decimals like 0.1 cannot be represented exactly, so the result is 0.30000000000000004. Use `math.isclose(a, b)` for float comparison, or `decimal.Decimal` when exact decimal math is needed (money).

**Q36. ➕🟡 Is `bool` a subclass of `int`?**
**Answer:** Yes. `True == 1` and `False == 0`, so `True + True == 2`. That's why `isinstance(True, int)` is True.

**Q37. ➕🟡 What is the difference between `is` and `==` with small integers?**
**Answer:** `==` compares values; `is` compares identity (same object in memory). CPython caches small integers (-5 to 256) so `a = 100; b = 100; a is b` is True, but for `1000` it may be False. Never rely on this; use `is` only for `None`, `True`, `False`.

**Q38. ➕🟡 What does `id()` do?**
**Answer:** It returns the identity (in CPython, the memory address) of an object. It's useful to demonstrate that assignment doesn't copy: `b = a` gives `id(a) == id(b)`.

**Q39. ➕🟡 How are Python objects stored? "Name → object" model.**
**Answer:** Variables hold references to objects. Assignment copies the *reference*, not the object. This is why modifying a list through one name is visible through another name pointing to the same list, while for immutable types re-assignment simply points the name elsewhere.

**Q40. 🟢 What are truthy and falsy values?**
**Answer:** In conditions Python treats certain values as False: `False, None, 0, 0.0, 0j, "", [], (), {}, set(), range(0)`. Everything else is truthy — including `" "` (a space) and `"0"`. So we can write `if items:` instead of `if len(items) > 0:`.

---

# Chapter 5 — Operators

**Q41. 🟢 Types of operators in Python?**
**Answer:** Arithmetic (`+ - * / // % **`), comparison (`== != > < >= <=`), logical (`and or not`), assignment (`= += -= ...`), membership (`in`, `not in`), identity (`is`, `is not`), bitwise (`& | ^ ~ << >>`).

**Q42. 🟢 Difference between `/`, `//` and `%`?**
**Answer:** `/` is true division and always returns a float (`10/5 = 2.0`). `//` is floor division — result rounded *down* (`10//3 = 3`, `-7//2 = -4`). `%` gives the remainder (`10 % 3 = 1`).

**Q43. 🟢 What is the difference between `==` and `is`?**
**Answer:** `==` checks whether two objects have the **same value**; `is` checks whether they are the **same object** in memory.
```python
a = [1, 2]; b = [1, 2]
a == b   # True
a is b   # False
```
Use `is` mainly for `None` comparison.

**Q44. 🟡 Short-circuit evaluation — what do `and`/`or` actually return?**
**Answer:** They return one of the *operands*, not necessarily True/False. `a and b` returns `a` if `a` is falsy, else `b`. `a or b` returns `a` if `a` is truthy, else `b`. Evaluation stops as soon as the result is known.
```python
0 or "default"      # 'default'
"hi" and "there"    # 'there'
```
This is why `name = user_input or "Guest"` works.

**Q45. 🟡 What is operator precedence? Give the order.**
**Answer:** The order in which Python evaluates operators: `()` → `**` → unary `+ - ~` → `* / // %` → `+ -` → shifts → `&` → `^` → `|` → comparisons → `not` → `and` → `or`. When unsure, use parentheses. `10 + 5 * 2 = 20`, and `True or False and False` is `True` because `and` binds tighter than `or`.

**Q46. 🟡 What does `2 ** 3 ** 2` give?**
**Answer:** `512`. The `**` operator is right-associative: `3 ** 2 = 9`, then `2 ** 9 = 512`.

**Q47. 🟡 Explain bitwise operators with an example.**
**Answer:** They work on the binary representation. `5 & 3 = 1` (101 & 011 = 001), `5 | 3 = 7`, `5 ^ 3 = 6`, `~5 = -6` (`-(x+1)`), `5 << 1 = 10` (multiply by 2), `10 >> 1 = 5` (floor-divide by 2).

**Q48. ➕🟡 Chained comparison — what does `1 < x < 10` mean?**
**Answer:** Python allows chaining: it's equivalent to `1 < x and x < 10` but `x` is evaluated once. Neat for range checks.

**Q49. ➕🟡 What is the walrus operator `:=`?**
**Answer:** Assignment expression (Python 3.8+): assigns and returns the value in one expression.
```python
if (n := len(data)) > 10:
    print(f"too long: {n}")
```

**Q50. ➕🟢 How do `in` and `not in` behave on strings, lists, dicts?**
**Answer:** String: substring check (case-sensitive). List/tuple: element membership (O(n)). Dict: checks *keys*, not values. Set/dict lookup is O(1) average, list is O(n).

**Q51. ➕🟢 What is `x += 1` — is it same as `x = x + 1`?**
**Answer:** For immutable types yes. For mutable types like lists, `+=` modifies in place (calls `__iadd__`) whereas `x = x + y` creates a new list. This shows up when another name refers to the same list.

---

# Chapter 6 — String Operations

**Q52. 🟢 Are strings mutable? What does that mean in practice?**
**Answer:** No, strings are immutable. You can't do `s[0] = "K"`. Methods like `upper()`, `replace()` return a *new* string and the original is unchanged. To "modify", build a new one: `s = "K" + s[1:]`.

**Q53. 🟢 Explain string indexing and slicing, including negative indexes.**
**Answer:** Indexing starts at 0; negative indexing starts from the end (`-1` last). Slicing is `s[start:end:step]` — start included, end excluded.
```python
s = "Python"
s[0]      # 'P'
s[-1]     # 'n'
s[1:4]    # 'yth'
s[::2]    # 'Pto'
s[::-1]   # 'nohtyP'
```

**Q54. 🟢 How do you reverse a string? Check if it is a palindrome?**
**Answer:**
```python
def is_palindrome(s):
    s = s.lower()
    return s == s[::-1]
```
Slicing with step -1 reads the string right to left.

**Q55. 🟢 Name common string methods.**
**Answer:** `lower, upper, title, capitalize, swapcase, strip/lstrip/rstrip, replace, split, join, find/index, count, startswith/endswith, isalpha/isdigit/isalnum/isspace, zfill, center`. Important difference: `find()` returns `-1` if not found, `index()` raises `ValueError`.

**Q56. 🟢 f-strings vs `format()` vs `%` formatting?**
**Answer:** f-strings (`f"Hi {name}"`) are the modern, most readable and fastest way, and can contain expressions (`{a+b}`). `str.format()` uses placeholders (`"{} {}".format(a, b)`) and is useful with positional control. `%` formatting (`"%s is %d" % (n, a)`) is old style, still seen in legacy code.

**Q57. 🟡 `join()` vs `+` for concatenation — which is better in a loop?**
**Answer:** `"".join(list_of_strings)`. Since strings are immutable, `s += x` in a loop creates a new string every time (O(n²) in the worst case); `join` builds it once (O(n)).

**Q58. 🟢 `split()` vs `join()`?**
**Answer:** They're opposites. `"a,b,c".split(",")` → `['a','b','c']`; `"-".join(['a','b','c'])` → `'a-b-c'`. `split()` without arguments splits on any whitespace and ignores extra spaces.

**Q59. 🟢 What are escape characters? What are raw strings?**
**Answer:** Escape sequences start with a backslash: `\n` newline, `\t` tab, `\\` backslash, `\'` and `\"` quotes. A raw string (`r"C:\new\test"`) treats backslashes literally — useful for Windows paths and regex patterns.

**Q60. 🟢 What happens with `"Hi" * 3`? Can you add a string and an int?**
**Answer:** `"Hi" * 3` → `"HiHiHi"` (repetition). `"Age: " + 21` raises `TypeError`; convert first: `"Age: " + str(21)` or use an f-string.

**Q61. ➕🟡 Count vowels in a string / count the frequency of each character.**
**Answer:**
```python
s = "banana"
vowels = sum(1 for c in s.lower() if c in "aeiou")

from collections import Counter
Counter(s)    # Counter({'a': 3, 'n': 2, 'b': 1})
```

**Q62. ➕🟡 Check whether two strings are anagrams.**
**Answer:** Two strings are anagrams if they have the same characters with the same counts.
```python
def is_anagram(a, b):
    return sorted(a.lower()) == sorted(b.lower())
# or Counter(a.lower()) == Counter(b.lower())  -> O(n)
```

**Q63. ➕🟡 What is the difference between `str` and `bytes`? What are `encode()`/`decode()`?**
**Answer:** `str` is a sequence of Unicode characters; `bytes` is a sequence of raw bytes. `"é".encode("utf-8")` converts str → bytes, and `b.decode("utf-8")` converts back. Mismatched encoding gives `UnicodeDecodeError`.

**Q64. ➕🔴 What is string interning?**
**Answer:** CPython may store only one copy of some strings (identifiers, short strings without spaces) so identical literals share the same object, saving memory and speeding comparison. That's why `"hello" is "hello"` can be True, but you should never depend on it; use `==`.

**Q65. ➕🟢 `capitalize()` vs `title()`?**
**Answer:** `capitalize()` only uppercases the first character of the whole string and lowercases the rest; `title()` uppercases the first letter of every word.

---

# Chapter 7 — Control Flow

**Q66. 🟢 Explain `if`, `elif`, `else`. Does Python check all conditions?**
**Answer:** Python checks conditions top to bottom and executes the block of the **first** true condition, then skips the rest. `else` runs only if all previous conditions were false.
```python
if marks >= 90: grade = "A"
elif marks >= 75: grade = "B"
else: grade = "C"
```

**Q67. 🟢 What is the ternary operator in Python?**
**Answer:** A one-line if-else expression: `value_if_true if condition else value_if_false`.
```python
status = "Adult" if age >= 18 else "Minor"
```
Use only for simple conditions; for complex logic use normal if-else.

**Q68. 🟡 What is `match-case`? Which version introduced it?**
**Answer:** Structural pattern matching, introduced in Python 3.10. It compares a value against patterns; `case _` is the default. It is similar to switch in other languages but more powerful — it can match sequences, dicts, classes and use guards.
```python
match command:
    case "start": print("Starting")
    case "stop":  print("Stopping")
    case _:       print("Unknown")
```

**Q69. 🟢 What are truthy and falsy values? Is `" "` truthy?**
**Answer:** Falsy: `False, None, 0, 0.0, "", [], (), {}, set()`. Everything else is truthy. `" "` (a single space) is **truthy** because the string is not empty.

**Q70. 🟢 What is a nested condition?**
**Answer:** An `if` inside another `if`; the inner check runs only when the outer is true. Example: first check `age >= 18`, then inside check `has_id`. Don't nest too deeply; combine with `and` or return early.

**Q71. ➕🟡 How did people write switch-case before Python 3.10?**
**Answer:** With if/elif chains or a dictionary mapping:
```python
actions = {"start": start, "stop": stop}
actions.get(cmd, unknown)()
```

**Q72. ➕🟢 Why is `if x == True:` considered bad style?**
**Answer:** It's redundant and can be wrong for truthy values. Write `if x:` — and use `is None` / `is not None` for None checks.

**Q73. ➕🟢 What is the `pass` statement used for?**
**Answer:** A no-op placeholder. Python needs at least one statement in a block, so `pass` lets you define an empty function, class or branch to fill in later.

---

# Chapter 8 — Loops and Iteration

**Q74. 🟢 `for` loop vs `while` loop — when to use which?**
**Answer:** `for` iterates over a sequence/iterable when the number of iterations is known (`for ch in "abc"`, `for i in range(5)`). `while` repeats as long as a condition is true, used when the count isn't known in advance (retry until password is correct). `while` risks an infinite loop if the condition never becomes false.

**Q75. 🟢 Explain `break`, `continue` and `pass`.**
**Answer:** `break` exits the loop completely. `continue` skips the rest of the current iteration and moves to the next. `pass` does nothing — it's just a placeholder.

**Q76. 🟡 What is `for-else`? When does the `else` run?**
**Answer:** The `else` block runs when the loop finishes **normally** (without hitting `break`). It's useful for search patterns:
```python
for n in numbers:
    if n == target:
        print("found"); break
else:
    print("not found")
```

**Q77. 🟢 Explain `range()` with its three forms.**
**Answer:** `range(stop)` → 0 to stop-1; `range(start, stop)`; `range(start, stop, step)`. The stop value is excluded; step can be negative (`range(5, 0, -1)` → 5,4,3,2,1).

**Q78. 🟡 Is `range()` a list? Why is it memory efficient?**
**Answer:** In Python 3 `range` is a lazy immutable sequence object that stores only start, stop and step, not all the numbers. So `range(10**9)` takes almost no memory, supports `len()`, indexing and O(1) membership checks.

**Q79. 🟢 What does `enumerate()` do?**
**Answer:** It gives `(index, value)` pairs while looping, so you don't need a manual counter. `enumerate(seq, start=1)` changes the starting index.
```python
for i, fruit in enumerate(["apple", "mango"], start=1):
    print(i, fruit)
```

**Q80. 🟢 What does `zip()` do? What if lengths differ?**
**Answer:** It pairs items from multiple iterables position by position. It stops at the **shortest** iterable. Use `itertools.zip_longest` to continue to the longest, and `dict(zip(keys, values))` to build dicts.

**Q81. 🟡 Explain the iterator protocol, `iter()` and `next()`.**
**Answer:** An *iterable* is anything you can loop over (has `__iter__`). An *iterator* is an object that returns values one by one with `__next__`. `iter(obj)` gets an iterator; `next(it)` gets the next value; when exhausted it raises `StopIteration`. A `for` loop does exactly this internally and catches `StopIteration` for you.

**Q82. 🟡 What is `StopIteration`?**
**Answer:** The exception an iterator raises when there are no more values. The `for` loop handles it silently to end the loop; if you call `next()` manually you must handle it or pass a default: `next(it, None)`.

**Q83. 🟢 What is an infinite loop? How to avoid it?**
**Answer:** A loop whose condition never becomes false, e.g. a `while` loop where you forget to update the counter. Always ensure the loop variable changes, or use a clear exit with `break`.

**Q84. ➕🟡 What happens if you modify a list while iterating over it?**
**Answer:** It causes skipped elements or unexpected behaviour, because the indexes shift. Iterate over a copy (`for x in lst[:]`) or build a new list with a list comprehension.
```python
nums = [1, 2, 3, 4]
nums = [n for n in nums if n % 2 == 0]
```

**Q85. ➕🟢 Is the loop variable available after the loop?**
**Answer:** Yes. Python has no block scope, so after `for i in range(3)` the variable `i` still exists with its last value (2). If the iterable was empty, it would be undefined.

**Q86. ➕🟡 Print a star pattern using nested loops.**
**Answer:**
```python
for i in range(1, 4):
    print("*" * i)
```
The outer loop controls the rows; for each outer iteration the inner loop (or string repetition) runs completely.

**Q87. ➕🟢 How can you loop over a dictionary?**
**Answer:** `for k in d` (keys), `for v in d.values()`, `for k, v in d.items()`.

---

# Chapter 9 — Data Structures

## 9.1 Lists

**Q88. 🟢 What is a list? Its main properties?**
**Answer:** An ordered, mutable collection written with `[]`. It allows duplicates and mixed data types, and each element has an index. Example: `["Rahul", 21, True]`.

**Q89. 🟢 `append()` vs `extend()` vs `insert()`?**
**Answer:** `append(x)` adds *one* item at the end (a list added with append becomes a nested list). `extend(iterable)` adds *each element* of the iterable. `insert(i, x)` adds at a specific index.
```python
a = [1, 2]
a.append([3, 4])   # [1, 2, [3, 4]]
b = [1, 2]
b.extend([3, 4])   # [1, 2, 3, 4]
```

**Q90. 🟢 `remove()` vs `pop()` vs `del` vs `clear()`?**
**Answer:** `remove(value)` deletes the first matching value (ValueError if missing). `pop(i)` removes and *returns* the item at an index (last by default). `del lst[i]` / `del lst[a:b]` removes by index or slice. `clear()` empties the list.

**Q91. 🟢 `sort()` vs `sorted()`?**
**Answer:** `list.sort()` sorts the list **in place** and returns `None`; `sorted(iterable)` returns a **new** sorted list and works on any iterable. Both accept `key=` and `reverse=True`, and the sort is stable (Timsort).
```python
people.sort(key=lambda p: p["age"], reverse=True)
```

**Q92. 🟡 What is list comprehension? Why use it?**
**Answer:** A concise way to build a list from an iterable with an optional filter: `[expr for item in iterable if condition]`. It is shorter and usually faster than an equivalent loop with append.
```python
squares = [n * n for n in range(1, 6)]
evens   = [n for n in range(10) if n % 2 == 0]
```

**Q93. 🟡 Shallow copy vs deep copy?**
**Answer:** A shallow copy (`copy()`, `list(x)`, `x[:]`) creates a new outer list but the *inner mutable objects are shared*. A deep copy (`copy.deepcopy`) recursively copies everything so the copy is fully independent. This matters for nested lists.
```python
import copy
a = [[1, 2], [3, 4]]
b = a.copy();         b[0][0] = 99   # a also changes
c = copy.deepcopy(a); c[0][0] = 5    # a unaffected
```

**Q94. 🟢 What is the difference between `b = a` and `b = a.copy()`?**
**Answer:** `b = a` does not copy — both names refer to the *same* list, so changes through one are visible via the other. `a.copy()` creates a new list object.

**Q95. 🟡 How do you remove duplicates from a list? Preserving order?**
**Answer:** `list(set(x))` is fastest but doesn't keep order. To preserve order: `list(dict.fromkeys(x))` (dicts keep insertion order).

**Q96. 🟡 Time complexity of common list operations?**
**Answer:** Index access O(1); `append` amortized O(1); `pop()` from end O(1); `insert(0, x)` and `pop(0)` O(n); `x in list` O(n); `sort` O(n log n). That's why `deque` is better for queues and `set` for membership tests.

**Q97. ➕🟡 Why does `[[0] * 3] * 3` behave strangely?**
**Answer:** The outer `* 3` repeats the *same inner list reference* three times, so changing one row changes all. Use a comprehension:
```python
grid = [[0] * 3 for _ in range(3)]
```

**Q98. ➕🟢 How to find the second largest element in a list?**
**Answer:**
```python
unique = sorted(set(nums))
second = unique[-2]
```
Or in one pass keep track of `largest` and `second` for O(n).

**Q99. ➕🟢 How do you flatten a nested list?**
**Answer:**
```python
nested = [[1, 2], [3, 4]]
flat = [x for sub in nested for x in sub]
```
For arbitrary depth use recursion.

**Q100. ➕🟢 Slicing: does it modify the original list? What does `lst[::-1]` do?**
**Answer:** Slicing returns a *new* list (shallow copy of that part); the original is untouched. `lst[::-1]` returns a reversed copy, while `lst.reverse()` reverses in place and returns `None`.

## 9.2 Tuples

**Q101. 🟢 List vs tuple?**
**Answer:** Both are ordered and allow duplicates, but lists are **mutable** (`[]`) and tuples are **immutable** (`()`). Tuples are slightly faster and use less memory, can be used as dictionary keys / set elements (if their contents are hashable), and signal "this data should not change".

**Q102. 🟢 How do you create a single-element tuple?**
**Answer:** With a trailing comma: `t = (5,)`. Without the comma, `(5)` is just the integer 5 in parentheses.

**Q103. 🟡 If tuples are immutable, how can a tuple containing a list be changed?**
**Answer:** The tuple only holds *references*; those references can't change, but the list object it points to is mutable. So `t = ([1, 2], "x"); t[0][1] = 99` works, whereas `t[0] = [..]` raises `TypeError`.

**Q104. 🟢 What is tuple packing and unpacking?**
**Answer:** Packing: `student = "Aman", 21, "Python"` creates a tuple. Unpacking: `name, age, course = student` assigns each element to a variable; the counts must match or you get `ValueError`.

**Q105. 🟡 What is extended unpacking (`*`)?**
**Answer:** The starred variable collects the leftover values *as a list*: `first, *middle, last = (10, 20, 30, 40, 50)` → `first=10`, `middle=[20, 30, 40]`, `last=50`.

**Q106. 🟡 What is a `namedtuple`?**
**Answer:** A tuple subclass whose fields can be accessed by name as well as index, making code more readable while staying immutable and lightweight.
```python
from collections import namedtuple
Student = namedtuple("Student", ["name", "age"])
s = Student("Aman", 21)
s.name, s[1]
```

**Q107. ➕🟡 Why are tuples faster than lists?**
**Answer:** They're immutable so Python can store them more compactly and optimise them (constant tuples can be created at compile time, no over-allocation). The speed difference is small but real for creation and iteration.

**Q108. ➕🟢 What methods do tuples have?**
**Answer:** Only two: `count(x)` and `index(x)`, because they can't be modified.

## 9.3 Dictionaries

**Q109. 🟢 What is a dictionary? Is it ordered?**
**Answer:** A mutable collection of **key-value pairs** written with `{}`. Keys must be unique and hashable (immutable types like str, int, tuple). Since Python 3.7 dictionaries preserve **insertion order** officially.

**Q110. 🟢 `d[key]` vs `d.get(key)`?**
**Answer:** `d[key]` raises `KeyError` if the key is missing; `d.get(key)` returns `None` (or a default you provide: `d.get(key, 0)`) and never raises.

**Q111. 🟢 How do you add, update and delete items?**
**Answer:** `d["age"] = 22` adds or updates. `d.update({"city": "Delhi"})` merges. `d.pop("age")` removes a key and returns its value; `del d["age"]` removes it; `popitem()` removes the last inserted pair; `clear()` empties it.

**Q112. 🟢 How do you iterate over a dictionary?**
**Answer:**
```python
for key in d: ...
for value in d.values(): ...
for key, value in d.items(): ...
```

**Q113. 🟡 How do you merge two dictionaries?**
**Answer:** `a.update(b)` modifies `a`; in Python 3.9+ `a | b` creates a new dict; `{**a, **b}` also works in older versions. For duplicate keys, the **right-hand** dict wins.

**Q114. 🟡 What is a dictionary comprehension?**
**Answer:** `{k: v for ...}`, e.g. `{n: n*n for n in range(5) if n % 2 == 0}` → `{0: 0, 2: 4, 4: 16}`. Also handy for inverting a dict: `{v: k for k, v in d.items()}`.

**Q115. 🟡 Why can't a list be a dictionary key?**
**Answer:** Keys must be **hashable** — their hash must never change. Lists are mutable and unhashable (`TypeError: unhashable type: 'list'`). Use a tuple instead.

**Q116. 🔴 How does a dictionary work internally? Complexity?**
**Answer:** It is a **hash table**: Python computes `hash(key)` to find the slot where the value is stored, so lookup, insert and delete are O(1) on average. Collisions are handled by probing; worst case is O(n), but rare. Since 3.6/3.7 it also keeps a compact array of entries to preserve insertion order.

**Q117. 🟡 What is `setdefault()` and when do you use it?**
**Answer:** `d.setdefault(key, default)` returns the value if the key exists, otherwise inserts the default and returns it. It's useful for grouping: `d.setdefault(k, []).append(v)`. `defaultdict` does the same more cleanly.

**Q118. 🟡 Count word frequency in a sentence.**
**Answer:**
```python
from collections import Counter
words = "to be or not to be".split()
Counter(words)          # Counter({'to': 2, 'be': 2, 'or': 1, 'not': 1})
# or manually:
freq = {}
for w in words:
    freq[w] = freq.get(w, 0) + 1
```

**Q119. ➕🟡 What is a nested dictionary and how do you access it safely?**
**Answer:** A dict inside a dict, e.g. `students["s1"]["name"]`. Chain `.get()` to avoid `KeyError`: `students.get("s9", {}).get("name")`. Very common with JSON/API responses.

**Q120. ➕🟢 Dictionary vs list — when to use which?**
**Answer:** Use a list for an ordered collection accessed by position; use a dict when you need labelled data or fast lookup by key (O(1) vs O(n) search).

## 9.4 Sets

**Q121. 🟢 What is a set? Its properties?**
**Answer:** An unordered, mutable collection of **unique** elements written with `{}` or `set()`. No indexing or slicing, elements must be hashable, and membership checks are O(1) on average.

**Q122. 🟢 How do you create an empty set? Why not `{}`?**
**Answer:** `set()`. `{}` creates an empty **dictionary**.

**Q123. 🟢 How do you remove duplicates from a list using a set?**
**Answer:** `unique = list(set(numbers))`. Note the order is not guaranteed.

**Q124. 🟢 Explain set operations: union, intersection, difference, symmetric difference.**
**Answer:** For `a = {1,2,3}`, `b = {3,4,5}`: union `a | b` = `{1,2,3,4,5}`; intersection `a & b` = `{3}`; difference `a - b` = `{1,2}`; symmetric difference `a ^ b` = `{1,2,4,5}` (items in either but not both).

**Q125. 🟢 `remove()` vs `discard()` vs `pop()`?**
**Answer:** `remove(x)` raises `KeyError` if missing; `discard(x)` does nothing if missing; `pop()` removes and returns an *arbitrary* element.

**Q126. 🟡 What is a `frozenset`?**
**Answer:** An immutable version of a set. Since it is hashable, it can be used as a dictionary key or as an element of another set. It supports read-only operations like union and intersection but not `add`/`remove`.

**Q127. 🟡 Subset, superset and disjoint?**
**Answer:** `a.issubset(b)` (`a <= b`): all items of a are in b. `a.issuperset(b)` (`a >= b`): a contains all of b. `a.isdisjoint(b)`: no common items.

**Q128. ➕🟡 Why is `x in my_set` faster than `x in my_list`?**
**Answer:** A set uses hashing — O(1) average — while a list scans elements one by one — O(n). For large collections and repeated membership checks, convert the list to a set first.

## 9.5 Collections Module

**Q129. 🟡 What is `Counter`? Its useful methods?**
**Answer:** A dict subclass for counting hashable items. `Counter("banana")` → `{'a':3,'n':2,'b':1}`. Useful: `most_common(n)`, `update()`, `subtract()`, `elements()`; and you can add/subtract counters.

**Q130. 🟡 What is `defaultdict`? How is it different from a normal dict?**
**Answer:** It automatically creates a default value for a missing key using a factory (`int`, `list`, `set`), so no `KeyError` and no manual existence check.
```python
from collections import defaultdict
groups = defaultdict(list)
groups["Python"].append("Aman")
```

**Q131. 🟡 What is `deque`? When is it better than a list?**
**Answer:** A double-ended queue with O(1) append/pop on **both** ends (`append`, `appendleft`, `pop`, `popleft`). A list's `pop(0)`/`insert(0)` are O(n). Use deque for queues, BFS, sliding windows and undo history; it also supports `maxlen` and `rotate()`.

**Q132. 🟡 What is `OrderedDict`? Do we still need it?**
**Answer:** A dict that remembers insertion order. Normal dicts do too since 3.7, but `OrderedDict` adds `move_to_end()` and `popitem(last=False)` and compares order in `==`, which is useful for LRU caches.

**Q133. 🟡 What is `ChainMap`?**
**Answer:** Groups several dicts into one view without merging; lookup checks them left to right, the first match wins. Perfect for layered configuration — user settings over defaults.

**Q134. ➕🟡 Implement a stack and a queue in Python.**
**Answer:** Stack (LIFO): a list with `append()` / `pop()`. Queue (FIFO): `collections.deque` with `append()` / `popleft()` — not a list, because `pop(0)` is O(n). For thread-safe use `queue.Queue`.

**Q135. ➕🟡 `set` vs `list` vs `tuple` vs `dict` — quick comparison.**
**Answer:** List: ordered, mutable, duplicates OK. Tuple: ordered, immutable, duplicates OK. Set: unordered, mutable, unique only. Dict: key→value, keys unique, ordered by insertion (3.7+).

---

# Chapter 10 — Functions

**Q136. 🟢 What is a function? Why use functions?**
**Answer:** A reusable block of code that performs one task and runs only when called. Benefits: avoids repetition (DRY), makes code organised, readable, testable and easy to maintain.
```python
def greet(name):
    return f"Hello {name}"
```

**Q137. 🟢 Parameters vs arguments?**
**Answer:** Parameters are the variable names in the function *definition*; arguments are the actual values passed in the function *call*. In `def greet(name)` → `name` is the parameter; in `greet("Riya")` → `"Riya"` is the argument.

**Q138. 🟢 Types of arguments in Python?**
**Answer:** Positional, keyword, default, variable-length positional (`*args`) and variable-length keyword (`**kwargs`).

**Q139. 🟢 What are `*args` and `**kwargs`?**
**Answer:** `*args` collects extra positional arguments into a **tuple**; `**kwargs` collects extra keyword arguments into a **dict**. The names are convention; the `*` and `**` matter. They make functions flexible and are used heavily in decorators.
```python
def show(*args, **kwargs):
    print(args, kwargs)
show(1, 2, name="Aman")    # (1, 2) {'name': 'Aman'}
```

**Q140. 🟢 What is the correct order of parameters in a function definition?**
**Answer:** Normal parameters → default parameters → `*args` → `**kwargs`. Example: `def f(a, b=2, *args, **kwargs)`. A non-default parameter can't follow a default one.

**Q141. 🟢 `return` vs `print`? What does a function without `return` give?**
**Answer:** `print` only displays a value; `return` sends a value back to the caller so it can be stored or used. A function with no `return` returns `None` automatically.

**Q142. 🟢 How can a function return multiple values?**
**Answer:** By separating them with commas — Python packs them into a **tuple**, which you can unpack: `total, diff = calculate(20, 10)`.

**Q143. 🔴 The mutable default argument trap — explain.**
**Answer:** Default values are evaluated **once**, when the function is defined, not on each call. So a mutable default like a list is shared across calls.
```python
def add_item(item, items=[]):     # BAD
    items.append(item); return items
add_item("A")   # ['A']
add_item("B")   # ['A', 'B']  <- surprise

def add_item(item, items=None):   # GOOD
    if items is None:
        items = []
    items.append(item); return items
```

**Q144. 🟡 What is a keyword argument? What is the rule about order?**
**Answer:** Passing values by parameter name, e.g. `student(age=21, name="Aman")`; the order doesn't matter. Positional arguments must come **before** keyword arguments in a call.

**Q145. 🟡 What is a docstring and how do you access it?**
**Answer:** A triple-quoted string as the first statement of a function/class/module that documents it. Access via `func.__doc__` or `help(func)`.

**Q146. ➕🔴 Are arguments passed by value or by reference in Python?**
**Answer:** Neither exactly — Python uses **pass by object reference** (call by sharing). The function receives a reference to the same object. If the object is mutable and you modify it in place, the caller sees the change; if you re-assign the parameter name, the caller's variable is not affected.
```python
def f(lst):
    lst.append(1)     # visible outside
    lst = [9]         # rebinding only inside
```

**Q147. ➕🟡 What are positional-only and keyword-only arguments?**
**Answer:** After a bare `*` in the signature, parameters must be passed by keyword (`def f(a, *, b)`). Before a `/`, parameters must be positional (`def f(a, /, b)`, Python 3.8+). They make APIs clearer and safer.

**Q148. ➕🟢 What is a recursive function? What are its dangers?**
**Answer:** A function that calls itself. It needs a **base case** to stop. Without it (or with very deep recursion) Python raises `RecursionError` — the default limit is about 1000 calls (`sys.getrecursionlimit()`). Python doesn't optimise tail calls, so deep problems should use loops.

**Q149. ➕🟢 What's the difference between a function and a method?**
**Answer:** A function is independent and called by name; a method is a function defined inside a class and called on an object (or class), and an instance method receives the object as `self`.

---

# Chapter 11 — Advanced Functions

**Q150. 🟡 What does "functions are first-class objects" mean?**
**Answer:** Functions are objects, so they can be assigned to variables, passed as arguments, returned from other functions and stored in data structures. This is the foundation for decorators, callbacks and higher-order functions.

**Q151. 🟢 What is a lambda function? Its limitations?**
**Answer:** A small anonymous function with a single expression: `lambda args: expression`; it returns the result automatically. Limitations: only one expression (no statements, no assignments), harder to debug, no docstring. Use for short throw-away functions, e.g. as a `key=`.
```python
people.sort(key=lambda p: p["age"])
```

**Q152. 🟡 Explain `map()`, `filter()` and `reduce()`.**
**Answer:** `map(func, iterable)` applies the function to every item. `filter(func, iterable)` keeps items for which the function returns True. `reduce(func, iterable)` (from `functools`) combines all items into **one** value. In Python 3, `map` and `filter` return iterators, so wrap with `list()` to see results.
```python
list(map(lambda x: x*x, [1,2,3]))        # [1, 4, 9]
list(filter(lambda x: x%2==0, range(7))) # [0, 2, 4, 6]
reduce(lambda a, b: a+b, [1,2,3,4])      # 10
```

**Q153. 🟡 map/filter vs list comprehension — which is preferred?**
**Answer:** List comprehensions are generally considered more Pythonic and readable. `map`/`filter` are fine when you already have a named function (`map(str.upper, names)`), and they're lazy, which saves memory.

**Q154. 🟡 What is a closure?**
**Answer:** A closure is an inner function that **remembers variables from its enclosing function** even after the outer function has finished.
```python
def multiplier(n):
    def multiply(x):
        return x * n
    return multiply

double = multiplier(2)
double(5)    # 10
```
Closures are used for function factories, decorators and keeping private state.

**Q155. 🟡 What is a nested function and why use it?**
**Answer:** A function defined inside another function. It's only accessible within the outer function, which is useful for hiding helper logic, and it's the basis for closures and decorators.

**Q156. 🟡 What are function annotations / type hints? Does Python enforce them?**
**Answer:** Annotations describe the expected types: `def add(a: int, b: int) -> int`. Python does **not** enforce them at runtime; they help readability, IDEs and static checkers like `mypy`.

**Q157. 🟡 What is a higher-order function?**
**Answer:** A function that takes another function as an argument or returns a function (or both). `map`, `filter`, `sorted(key=...)` and decorators are examples.

**Q158. 🔴 What is the "late binding" problem in closures/lambdas?**
**Answer:** A closure looks up the variable when the function is *called*, not when it's defined. So:
```python
funcs = [lambda: i for i in range(3)]
[f() for f in funcs]       # [2, 2, 2]   (not 0, 1, 2)
```
Fix with a default argument: `lambda i=i: i`.

**Q159. 🟡 What is memoization? How does `lru_cache` help?**
**Answer:** Caching the results of expensive function calls so repeated calls with the same arguments return instantly. `functools.lru_cache` does it with a decorator, e.g. making recursive Fibonacci O(n) instead of exponential.
```python
from functools import lru_cache
@lru_cache(maxsize=None)
def fib(n):
    return n if n < 2 else fib(n-1) + fib(n-2)
```

**Q160. ➕🟢 Write a recursive factorial and Fibonacci.**
**Answer:**
```python
def factorial(n):
    return 1 if n <= 1 else n * factorial(n - 1)

def fib(n):
    return n if n < 2 else fib(n-1) + fib(n-2)   # use lru_cache for speed
```

---

# Chapter 12 — Scope and Namespaces

**Q161. 🟢 What is scope? What is a namespace?**
**Answer:** Scope is the region of code where a name is accessible. A namespace is a mapping from names to objects (like a dictionary of `name → object`). Different scopes (local, global, built-in) have their own namespaces, so the same name can exist in several without conflict.

**Q162. 🟢 Explain the LEGB rule.**
**Answer:** The order in which Python looks up a name: **L**ocal (current function) → **E**nclosing (outer functions) → **G**lobal (module level) → **B**uilt-in (`print`, `len`...). It stops at the first match. If not found anywhere → `NameError`.

**Q163. 🟢 What does the `global` keyword do?**
**Answer:** It tells Python that a name inside a function refers to the module-level variable, so assignment modifies the global instead of creating a new local one. Reading a global doesn't need it. Overusing globals is bad practice; prefer parameters and return values.

**Q164. 🟡 What does `nonlocal` do? How is it different from `global`?**
**Answer:** `nonlocal` lets an inner function modify a variable of the **nearest enclosing function** scope (not global). The variable must already exist there. It's typically used in closures like counters.
```python
def counter():
    count = 0
    def inc():
        nonlocal count
        count += 1
        return count
    return inc
```

**Q165. 🟡 What is variable shadowing?**
**Answer:** When a local variable has the same name as an outer/global one, the local one takes priority inside the function, "hiding" the outer one; the outer variable is unchanged.

**Q166. 🟡 Why do you get `UnboundLocalError`? How is it different from `NameError`?**
**Answer:** If you assign to a name anywhere inside a function, Python treats it as *local for the whole function*. Using it before the assignment (e.g. `count += 1` without `global`) raises `UnboundLocalError`. `NameError` means the name isn't found in any scope at all.

**Q167. 🟢 What are `locals()` and `globals()`?**
**Answer:** Built-ins that return the current local / global namespace as a dictionary. Mostly for debugging and learning.

**Q168. ➕🟢 Why is it bad to name a variable `list`, `str` or `max`?**
**Answer:** It shadows the built-in in your scope, so later `list(...)` or `max(...)` calls break with confusing errors like `TypeError: 'list' object is not callable`.

---

# Chapter 13 — Modules and Packages

**Q169. 🟢 What is a module? What is a package?**
**Answer:** A module is a single `.py` file with reusable code. A package is a folder containing modules (traditionally with an `__init__.py`). They're used to organise large programs, reuse code and avoid name clashes.

**Q170. 🟢 Different ways to import?**
**Answer:**
```python
import math                  # math.sqrt(4)
import math as m             # alias
from math import sqrt        # direct name
from math import sqrt, pow
from math import *           # avoid
```

**Q171. 🟢 Why is `from module import *` discouraged?**
**Answer:** It pollutes the namespace, can overwrite existing names, and makes it unclear where a name came from — hurting readability and debugging.

**Q172. 🟢 What does `if __name__ == "__main__":` do?**
**Answer:** `__name__` is `"__main__"` when the file is run directly, and the module's name when it's imported. This guard lets a file contain code (tests, a `main()`) that runs only when executed directly, not when imported. It's also **required** with multiprocessing on Windows.

**Q173. 🟡 What is `__init__.py` for?**
**Answer:** It marks a folder as a regular package, can be empty, and can contain package initialisation code or re-export names (`from .calculator import add`) so users can write `from mypackage import add`. Since Python 3.3 *namespace packages* also work without it.

**Q174. 🟡 Absolute vs relative imports?**
**Answer:** Absolute: full path from the project root (`from app.calculator import add`) — clear and preferred. Relative: based on current package location (`from .calculator import add`, `from ..utils import x`) — works only inside packages; run such modules with `python -m app.reports`.

**Q175. 🟡 How does Python search for modules? What is `sys.path`?**
**Answer:** Order: current/script directory → `PYTHONPATH` → standard library → site-packages (installed third-party). The full list is `sys.path`. Imported modules are cached in `sys.modules`.

**Q176. 🟡 What is a circular import and how do you fix it?**
**Answer:** Module A imports B and B imports A, so one is only partially loaded when the other needs it → `ImportError`/`AttributeError`. Fix by moving shared code to a third module, importing inside the function (lazy import), or restructuring the design.

**Q177. 🟢 What is the standard library? Name 5 modules.**
**Answer:** Modules shipped with Python, no installation needed: `math, random, datetime, os, sys, json, re, collections, itertools, pathlib, threading, asyncio`.

**Q178. ➕🟡 What does `dir(module)` and `help(module)` do?**
**Answer:** `dir()` lists the names (functions, classes, variables) available in a module/object; `help()` shows documentation.

**Q179. ➕🟡 What is `__all__`?**
**Answer:** A list in a module that defines which names are exported when someone does `from module import *`.

**Q180. ➕🟡 What happens when you import a module twice?**
**Answer:** The code runs only the first time; later imports reuse the cached module from `sys.modules`. To force a reload use `importlib.reload(module)`.

---

# Chapter 14 — Object-Oriented Programming

**Q181. 🟢 What is OOP? What are its four pillars?**
**Answer:** A programming style that organises code into **classes and objects** that bundle data and behaviour. The four pillars: **Encapsulation, Inheritance, Polymorphism, Abstraction**.

**Q182. 🟢 Class vs object?**
**Answer:** A class is a blueprint (e.g. `Student`); an object (instance) is a real item created from it (`student1 = Student("Aman")`). One class can create many objects, each with its own data.

**Q183. 🟢 What is `self`?**
**Answer:** A reference to the current object that is calling the method. Python passes it automatically as the first argument of an instance method; through `self` we access the object's attributes and other methods. It's a convention, not a keyword, but always use it.

**Q184. 🟢 What is `__init__`? Is it a constructor?**
**Answer:** A special method that runs automatically when an object is created and initialises its attributes. We call it the constructor, but technically `__new__` creates the object and `__init__` initialises it.

**Q185. 🟢 Instance variables vs class variables?**
**Answer:** Instance variables (`self.name`) belong to each object and are usually defined in `__init__`. Class variables are defined in the class body and are **shared by all** objects. Warning: a mutable class variable (e.g. a list) is shared, which can cause surprising bugs.

**Q186. 🟢 Explain encapsulation in Python. Does Python have private variables?**
**Answer:** Encapsulation bundles data and methods together and controls access to data. Python has no strict private; it uses conventions: `name` public, `_name` protected (internal use), `__name` private via **name mangling** (`_Class__name`). Use `@property` or getter/setter methods for controlled access.

**Q187. 🟢 What is inheritance? Types of inheritance?**
**Answer:** A child class reuses attributes and methods of a parent class (an *is-a* relationship). Types: single, multilevel, hierarchical, multiple and hybrid.
```python
class Animal:
    def eat(self): print("Eating")
class Dog(Animal):
    def bark(self): print("Barking")
```

**Q188. 🟡 What is MRO? How does Python resolve method calls in multiple inheritance?**
**Answer:** Method Resolution Order is the order in which Python searches classes for an attribute. It uses the **C3 linearization** algorithm: child first, then parents left to right, each class before its own parents, ending with `object`. View it with `ClassName.mro()`.

**Q189. 🟡 What is the diamond problem and how does Python handle it?**
**Answer:** When D inherits B and C, and both inherit A, which version of a method gets used? Python resolves it with the MRO (D → B → C → A → object), so each class appears once and `super()` calls follow that same order.

**Q190. 🟢 What is `super()`? Why use it?**
**Answer:** It calls the next method in the MRO, usually the parent's. It's mostly used inside `__init__` so the child can reuse the parent's initialisation: `super().__init__(name)`. It avoids hard-coding the parent name and works with multiple inheritance.

**Q191. 🟢 What is method overriding? Does Python support method overloading?**
**Answer:** Overriding: the child class defines a method with the same name as the parent to change its behaviour. Python does **not** support true overloading — the last definition wins. Instead use default arguments, `*args`, or `functools.singledispatch`.

**Q192. 🟢 What is polymorphism? Give an example.**
**Answer:** "Many forms" — the same method name behaves differently for different objects.
```python
for animal in [Dog(), Cat()]:
    animal.sound()      # Bark / Meow
```
Achieved via method overriding, duck typing and operator overloading.

**Q193. 🟡 What is duck typing?**
**Answer:** "If it walks like a duck and quacks like a duck, it's a duck." Python cares about what an object *can do* (has the needed method), not its class. Any object with `speak()` can be passed to a function that calls `obj.speak()`.

**Q194. 🟡 What is abstraction? How is it achieved?**
**Answer:** Hiding implementation details and exposing only essential features. In Python, using the `abc` module: an abstract base class with `@abstractmethod`; it can't be instantiated, and child classes must implement the abstract methods.

**Q195. 🟡 Encapsulation vs abstraction?**
**Answer:** Encapsulation is about *protecting and controlling access to data* (private attributes, properties). Abstraction is about *hiding complexity* — showing what an object does, not how.

**Q196. 🟡 Inheritance vs composition — when to use which?**
**Answer:** Inheritance = *is-a* (Dog is an Animal). Composition = *has-a* (Car has an Engine) — the class contains an object of another class. Prefer composition when there's no true is-a relationship because it's more flexible and less tightly coupled.

**Q197. 🟡 What are magic/dunder methods? Examples.**
**Answer:** Special methods with double underscores that Python calls automatically for built-in operations: `__init__` (creation), `__str__`/`__repr__` (printing), `__len__` (`len()`), `__getitem__` (`obj[i]`), `__add__` (`+`), `__eq__` (`==`), `__call__` (`obj()`), `__enter__/__exit__` (`with`), `__iter__/__next__` (loops), `__contains__` (`in`), `__bool__`.

**Q198. 🟡 `__str__` vs `__repr__`?**
**Answer:** `__str__` returns a **user-friendly** string (used by `print()` and `str()`); `__repr__` returns an **unambiguous developer** string, ideally something that recreates the object (`Student(name='Aman')`), used in the REPL and debugging. If only `__repr__` is defined, `print` falls back to it.

**Q199. 🟡 What is operator overloading? Show an example.**
**Answer:** Giving custom behaviour to operators for your own classes through dunder methods.
```python
class Money:
    def __init__(self, amt): self.amt = amt
    def __add__(self, other):
        if not isinstance(other, Money): return NotImplemented
        return Money(self.amt + other.amt)
print((Money(100) + Money(50)).amt)    # 150
```

**Q200. 🟡 What does `__call__` do?**
**Answer:** It makes an object callable like a function: `obj()` runs `obj.__call__()`. Useful for objects that hold state *and* act like functions, and for class-based decorators.

**Q201. 🟡 What are `__enter__` and `__exit__`?**
**Answer:** The context-manager protocol for the `with` statement. `__enter__` runs when the block starts (its return value goes after `as`); `__exit__` runs when the block ends, **even if an exception occurs**. Returning `True` from `__exit__` suppresses the exception.

**Q202. ➕🔴 `__new__` vs `__init__`?**
**Answer:** `__new__` is a static method that *creates and returns* the new instance (called first); `__init__` then *initialises* it. We override `__new__` for singletons or for immutable types like `int`/`str`/`tuple` subclasses.

**Q203. ➕🔴 If you define `__eq__`, what happens to `__hash__`?**
**Answer:** Python sets `__hash__` to `None`, making the class unhashable (can't be a dict key or set element), unless you also define `__hash__`. Rule: objects that compare equal must have the same hash.

**Q204. ➕🔴 What is `__slots__`?**
**Answer:** A class attribute that lists the only allowed attribute names; it removes the per-instance `__dict__`, saving memory and speeding attribute access, but prevents adding arbitrary new attributes.

**Q205. ➕🟡 What are `isinstance()` and `issubclass()`?**
**Answer:** `isinstance(obj, Class)` – is the object an instance of the class or its subclass? `issubclass(Child, Parent)` – does Child inherit from Parent?

**Q206. ➕🟡 How do you implement a Singleton in Python?**
**Answer:** Simplest: override `__new__` to return one stored instance; or just use a module (modules are singletons); or a decorator/metaclass.
```python
class Singleton:
    _inst = None
    def __new__(cls):
        if cls._inst is None:
            cls._inst = super().__new__(cls)
        return cls._inst
```

**Q207. ➕🟢 Which of these gets called: `__str__` or `__repr__` for `print(obj)`?**
**Answer:** `__str__`; if absent, Python falls back to `__repr__`.

---

# Chapter 15 — Advanced OOP

**Q208. 🟡 Instance method vs class method vs static method?**
**Answer:**
| | Instance method | `@classmethod` | `@staticmethod` |
|---|---|---|---|
| First parameter | `self` (the object) | `cls` (the class) | none |
| Can access instance data | Yes | No | No |
| Can access class data | Yes | Yes | No (not directly) |
| Typical use | object behaviour | alternate constructors, class-level state | utility/helper related to the class |

**Q209. 🟡 What is a class method used for? Give the "alternate constructor" example.**
**Answer:** It receives the class as `cls`, so it can create objects in a different way. E.g. building a Student from a string:
```python
class Student:
    def __init__(self, name, age):
        self.name, self.age = name, age
    @classmethod
    def from_string(cls, data):
        name, age = data.split("-")
        return cls(name, int(age))

s = Student.from_string("Aman-21")
```
Using `cls(...)` (not `Student(...)`) means subclasses get the right type.

**Q210. 🟡 What is a static method? When would you use it?**
**Answer:** A function placed inside a class that doesn't need `self` or `cls`. It's for utility logic that is logically related to the class — e.g. `MathHelper.add(a, b)` or a validation helper.

**Q211. 🟡 What is `@property`? Why use it?**
**Answer:** It lets a method be accessed like an attribute, so you can add validation or computed values without changing how callers use the class. It supports encapsulation: the public name `marks` reads/writes the private `_marks`.
```python
class Student:
    @property
    def marks(self): return self._marks
    @marks.setter
    def marks(self, v):
        if v < 0: raise ValueError("negative")
        self._marks = v
```

**Q212. 🟡 How do you create a read-only property?**
**Answer:** Define only the getter and no setter. Assigning then raises `AttributeError`. Good for computed values like `rectangle.area`.

**Q213. 🟡 What is an Abstract Base Class? Why use it?**
**Answer:** A class that defines a required structure for its children using `ABC` and `@abstractmethod`. It can't be instantiated; child classes must implement all abstract methods or they also can't be instantiated. It guarantees every payment class, for example, has a `pay()` method.
```python
from abc import ABC, abstractmethod
class Shape(ABC):
    @abstractmethod
    def area(self): ...
```

**Q214. 🟡 What is a mixin?**
**Answer:** A small, focused class that adds reusable behaviour to other classes through (multiple) inheritance — e.g. `JsonMixin` with `to_json()`. It's not meant to be used alone, and by convention its name ends with `Mixin`.

**Q215. 🔴 What is a metaclass?**
**Answer:** The class of a class. Objects are created from classes; classes are created from metaclasses. The default metaclass is `type`. A custom metaclass controls how a class is created (e.g. enforcing rules, auto-registering classes). It's advanced and rarely needed — as the saying goes, "if you wonder whether you need a metaclass, you don't."

**Q216. 🟡 What is a dataclass? What does it generate?**
**Answer:** A decorator (`@dataclass`, Python 3.7+) for classes that mainly store data. From annotated fields it auto-generates `__init__`, `__repr__` and `__eq__`, cutting boilerplate.
```python
from dataclasses import dataclass
@dataclass
class Student:
    name: str
    age: int
    course: str = "Python"
```

**Q217. 🟡 Why can't you use a list as a default value in a dataclass? What's the fix?**
**Answer:** A shared mutable default would be reused across all instances (and dataclass actually raises `ValueError`). Use `field(default_factory=list)` so each object gets its own list.

**Q218. 🟡 What is a frozen dataclass?**
**Answer:** `@dataclass(frozen=True)` makes instances immutable-like — assigning to a field raises `FrozenInstanceError`. Instances also become hashable, so they can be dict keys or set members.

**Q219. ➕🟡 Normal class vs dataclass?**
**Answer:** A normal class needs manual `__init__`, `__repr__`, `__eq__`. A dataclass generates them from type-annotated fields; it's best for data holders, while behaviour-heavy classes stay normal.

**Q220. ➕🔴 What is `__post_init__` in dataclasses?**
**Answer:** A hook that runs right after the generated `__init__`; used for validation or computing derived fields.

---

# Chapter 16 — File Handling & Exception Handling

## 16.1 File Operations

**Q221. 🟢 How do you open and read a file? Why prefer `with`?**
**Answer:** `open(path, mode, encoding="utf-8")`. The `with` statement automatically closes the file, even if an error occurs inside the block, so you never leak file handles.
```python
with open("data.txt", "r", encoding="utf-8") as f:
    content = f.read()
```

**Q222. 🟢 File modes: `r`, `w`, `a`, `x`, `b`, `+`?**
**Answer:** `r` read (error if missing, default); `w` write — creates the file or **erases** existing content; `a` append at the end; `x` create new, fails if it exists; `b` binary mode (`rb`, `wb`); `+` read and write (`r+`, `w+`, `a+`).

**Q223. 🟢 `read()` vs `readline()` vs `readlines()`?**
**Answer:** `read()` returns the whole file as one string; `readline()` returns one line; `readlines()` returns a list of all lines.

**Q224. 🟡 How do you read a very large file efficiently?**
**Answer:** Iterate over the file object line by line — it reads lazily and uses very little memory — instead of `read()` or `readlines()`.
```python
with open("big.log") as f:
    for line in f:
        process(line.strip())
```

**Q225. 🟢 `write()` vs `writelines()`? Does `write` add a newline?**
**Answer:** `write(text)` writes one string; `writelines(list_of_strings)` writes many. Neither adds newlines automatically — include `\n` yourself.

**Q226. 🟡 What are binary files and when do you use `rb`/`wb`?**
**Answer:** Files that store raw bytes — images, PDFs, audio, executables. Open with `rb`/`wb`; you work with `bytes` and don't pass an encoding.

**Q227. 🟡 `os` vs `pathlib`?**
**Answer:** `os`/`os.path` is the older function-based API (`os.path.join`, `os.listdir`, `os.remove`). `pathlib.Path` is the modern object-oriented way — `Path("data") / "file.txt"`, `.exists()`, `.read_text()`, `.mkdir()` — cleaner and cross-platform. Prefer `pathlib` in new code.

**Q228. 🟢 Why specify `encoding="utf-8"`?**
**Answer:** Text files are stored as bytes using some encoding. The default depends on the OS (on Windows it can be cp1252), so specifying `utf-8` makes the code portable and avoids `UnicodeDecodeError`.

**Q229. ➕🟡 What do `seek()` and `tell()` do?**
**Answer:** `tell()` returns the current position of the file pointer; `seek(n)` moves it to byte position `n` (e.g. `seek(0)` to re-read from the beginning).

**Q230. ➕🟡 How do you check if a file exists before opening?**
**Answer:** `os.path.exists(path)` or `Path(path).exists()` — but better to just try opening and handle `FileNotFoundError` (EAFP — "easier to ask forgiveness than permission"), which avoids race conditions.

## 16.2 Exception Handling

**Q231. 🟢 What is an exception? Why handle it?**
**Answer:** An error that occurs at runtime and, if not handled, stops the program. Handling it lets the program fail gracefully, show a clear message, clean up resources and possibly continue.

**Q232. 🟢 Explain `try`, `except`, `else`, `finally`.**
**Answer:** `try` – code that may fail. `except` – runs if that exception occurs. `else` – runs only if **no** exception occurred. `finally` – **always** runs, for cleanup.
```python
try:
    n = int(input())
except ValueError:
    print("Invalid")
else:
    print("OK", n)
finally:
    print("Done")
```

**Q233. 🟢 How do you handle multiple exceptions?**
**Answer:** Multiple `except` blocks (specific first, general `Exception` last), or one block with a tuple: `except (ValueError, TypeError):`. Python runs only the first matching block.

**Q234. 🟢 How do you get the error message?**
**Answer:** `except ValueError as e: print(e)`.

**Q235. 🟢 What's wrong with a bare `except:`?**
**Answer:** It catches everything, including `KeyboardInterrupt` and `SystemExit`, hides real bugs and gives no information. Catch specific exceptions, or at most `except Exception`.

**Q236. 🟢 `raise` — how and when do you use it? What is re-raising?**
**Answer:** `raise ValueError("Age cannot be negative")` triggers an exception manually, e.g. for validation. A bare `raise` inside an `except` block re-raises the current exception after, say, logging it.

**Q237. 🟡 How do you create a custom exception?**
**Answer:** Subclass `Exception` (name ends with `Error`), then raise it.
```python
class InsufficientBalanceError(Exception):
    pass

raise InsufficientBalanceError("Not enough balance")
```

**Q238. 🟡 Exception hierarchy — what is at the top?**
**Answer:** `BaseException` is the root. `Exception` (what you normally catch) inherits from it; `SystemExit`, `KeyboardInterrupt` and `GeneratorExit` sit directly under `BaseException`. Under `Exception`: `ArithmeticError` (`ZeroDivisionError`), `LookupError` (`IndexError`, `KeyError`), `OSError` (`FileNotFoundError`, `PermissionError`), `ValueError`, `TypeError`, etc.

**Q239. 🟡 Common built-in exceptions and when they occur?**
**Answer:** `ValueError` right type wrong value; `TypeError` wrong type for an operation; `NameError` undefined name; `IndexError` bad index; `KeyError` missing dict key; `ZeroDivisionError`; `FileNotFoundError`; `ImportError/ModuleNotFoundError`; `AttributeError` missing attribute; `StopIteration`.

**Q240. 🔴 Does `finally` run if there is a `return` in `try`? What if `finally` also returns?**
**Answer:** Yes, `finally` runs before the function actually returns. If `finally` itself has a `return`, it **overrides** the earlier return value (and even swallows exceptions), so avoid `return` inside `finally`.

**Q241. ➕🟡 What is exception chaining (`raise ... from ...`)?**
**Answer:** `raise NewError("msg") from original` links the new exception to the original cause, so the traceback shows both. Useful when wrapping low-level errors in higher-level ones.

**Q242. ➕🟡 What is `assert`? When should you use it?**
**Answer:** `assert condition, "message"` raises `AssertionError` if the condition is false. Use it for internal sanity checks/tests, **not** for validating user input, because assertions are removed when Python runs with `-O`.

**Q243. ➕🟡 EAFP vs LBYL?**
**Answer:** EAFP (Easier to Ask Forgiveness than Permission) — just try and handle the exception: the Pythonic style. LBYL (Look Before You Leap) — check conditions first with `if`. EAFP is often cleaner and avoids race conditions.

## 16.3 File Formats (CSV, JSON, XML)

**Q244. 🟢 How do you read and write CSV files?**
**Answer:** Use the `csv` module. Open with `newline=""` when writing.
```python
import csv
with open("s.csv", "w", newline="", encoding="utf-8") as f:
    w = csv.writer(f)
    w.writerow(["name", "age"])
    w.writerow(["Aman", 21])

with open("s.csv", encoding="utf-8") as f:
    for row in csv.reader(f):
        print(row)
```

**Q245. 🟡 `csv.reader` vs `csv.DictReader`?**
**Answer:** `reader` gives each row as a **list**; `DictReader` uses the first row as headers and gives each row as a **dict** (`row["name"]`), which is more readable. `writer`/`DictWriter` are the writing counterparts.

**Q246. 🟢 What is JSON? How do you work with it in Python?**
**Answer:** A lightweight text format for key-value data, widely used in APIs and config. Python's `json` module: `json.load(file)` / `json.dump(obj, file)` for files, `json.loads(string)` / `json.dumps(obj)` for strings. (The *s* stands for *string*.)

**Q247. 🟡 How do Python types map to JSON?**
**Answer:** `dict`→object, `list`/`tuple`→array, `str`→string, `int/float`→number, `True/False`→`true/false`, `None`→`null`. JSON keys must be strings.

**Q248. ➕🟡 How do you handle XML in Python?**
**Answer:** With the built-in `xml.etree.ElementTree`: parse a file, get the root, iterate over child elements and read `.text`/`.attrib`. (For untrusted XML, prefer `defusedxml` for security.)

---

# Chapter 17 — Advanced Python Concepts

## Decorators

**Q249. 🟡 What is a decorator? How does it work?**
**Answer:** A decorator is a function that takes a function, wraps it with extra behaviour and returns the new function — without modifying the original code. `@decorator` above a function is shorthand for `func = decorator(func)`. Used for logging, timing, caching, authentication, retry.
```python
def my_decorator(func):
    def wrapper(*args, **kwargs):
        print("Before")
        result = func(*args, **kwargs)
        print("After")
        return result
    return wrapper

@my_decorator
def greet(): print("Hello")
```

**Q250. 🟡 Why use `functools.wraps`?**
**Answer:** Without it the decorated function loses its identity — `greet.__name__` becomes `"wrapper"` and the docstring is lost. `@wraps(func)` copies the original function's metadata onto the wrapper, which matters for debugging, documentation and introspection.

**Q251. 🟡 How do you write a decorator that accepts arguments?**
**Answer:** Add one more outer layer: the outer function takes the decorator's arguments and returns the actual decorator.
```python
def repeat(times):
    def decorator(func):
        @wraps(func)
        def wrapper(*a, **k):
            for _ in range(times):
                func(*a, **k)
        return wrapper
    return decorator

@repeat(3)
def hi(): print("Hi")
```

**Q252. 🟡 What is the order when using multiple decorators?**
**Answer:** They are applied **bottom to top** (closest to the function first): `@d1 @d2 def f()` equals `f = d1(d2(f))`. At call time the outer wrapper (`d1`) runs first.

**Q253. 🟡 What is a class decorator? Name built-in decorators.**
**Answer:** A decorator applied to a class that receives and returns the (modified) class. Built-in/standard decorators: `@staticmethod`, `@classmethod`, `@property`, `@dataclass`, `@abstractmethod`, `@wraps`, `@lru_cache`, `@contextmanager`.

**Q254. ➕🟡 Write a timing decorator.**
**Answer:**
```python
import time
from functools import wraps

def timer(func):
    @wraps(func)
    def wrapper(*args, **kwargs):
        start = time.perf_counter()
        result = func(*args, **kwargs)
        print(f"{func.__name__} took {time.perf_counter()-start:.4f}s")
        return result
    return wrapper
```

## Generators and Iterators

**Q255. 🟡 Iterable vs iterator?**
**Answer:** An iterable has `__iter__` and can be looped (list, str, dict, range). An iterator has `__iter__` and `__next__`, returns one item at a time and remembers its position; it's obtained with `iter(iterable)`. Iterators are **one-time use** — once exhausted, they yield nothing.

**Q256. 🟡 What is a generator? What does `yield` do?**
**Answer:** A function that uses `yield` returns a generator object (an iterator). `yield` produces a value and **pauses** the function, saving its state; the next `next()` resumes right after it. Values are produced lazily, one at a time.
```python
def count_up(n):
    i = 1
    while i <= n:
        yield i
        i += 1
```

**Q257. 🟡 `return` vs `yield`?**
**Answer:** `return` ends the function and gives one final result. `yield` gives a value, pauses, and can be resumed later to give more values. Functions with `yield` produce generators.

**Q258. 🟡 Generator expression vs list comprehension?**
**Answer:** `[x*x for x in data]` builds the **entire list** in memory; `(x*x for x in data)` is lazy and produces one value at a time — memory-efficient for big data. A generator can be consumed only once and can't be indexed.

**Q259. 🟡 Why are generators memory efficient? Give a use case.**
**Answer:** They don't store all values; they compute each on demand (lazy evaluation). Use cases: processing huge files line by line, streaming data, infinite sequences, pipelines.

**Q260. 🟡 What is `yield from`?**
**Answer:** Delegates to another iterable/generator, yielding all its values — a cleaner replacement for a `for` loop that yields each item.

**Q261. ➕🔴 What is `send()` on a generator?**
**Answer:** It resumes the generator and passes a value that becomes the result of the `yield` expression inside it — enabling two-way communication (coroutine-style).

**Q262. 🟡 What is `itertools`? Name some tools.**
**Answer:** A standard-library module of fast, memory-efficient iterator tools: `count`, `cycle`, `repeat`, `chain`, `islice`, `combinations`, `permutations`, `product`, `groupby`, `zip_longest`.

## Context managers

**Q263. 🟡 What is a context manager? How do you create one?**
**Answer:** An object that handles setup and cleanup automatically around a `with` block. Two ways: a class with `__enter__`/`__exit__`, or a generator function with `@contextlib.contextmanager` where code before `yield` is setup and after is cleanup (put cleanup in `finally`).
```python
from contextlib import contextmanager

@contextmanager
def opened(path):
    f = open(path)
    try:
        yield f
    finally:
        f.close()
```

**Q264. 🟡 Why use context managers for resource management?**
**Answer:** They guarantee cleanup (closing files/connections, releasing locks) even when exceptions occur, avoiding resource leaks and forgotten `close()` calls.

## Regular expressions

**Q265. 🟡 What is a regular expression and how do you use it in Python?**
**Answer:** A pattern language for searching, matching, extracting, replacing and splitting text, via the `re` module. Always write patterns as raw strings (`r"\d+"`) to avoid escape confusion.

**Q266. 🟡 `re.search()` vs `re.match()` vs `re.fullmatch()`?**
**Answer:** `search` finds the first match **anywhere** in the string. `match` matches only at the **beginning**. `fullmatch` requires the **entire string** to match (best for validation). All return a match object or `None`.

**Q267. 🟡 `findall()` vs `finditer()`?**
**Answer:** `findall` returns a **list** of all matches (or the captured groups if the pattern has groups). `finditer` returns an **iterator of match objects**, giving positions too and using less memory for large text.

**Q268. 🟡 Explain `sub()` and `split()` in `re`.**
**Answer:** `re.sub(pattern, repl, text)` replaces matches and returns a new string; `re.split(pattern, text)` splits where the pattern matches — more powerful than `str.split` when separators vary.

**Q269. 🟡 Common metacharacters and classes?**
**Answer:** `.` any char, `^` start, `$` end, `*` 0+, `+` 1+, `?` 0 or 1, `{n,m}` range, `[]` set, `|` OR, `()` group, `\d` digit, `\w` word char, `\s` whitespace, `\b` word boundary.

**Q270. 🟡 What are capturing and non-capturing groups?**
**Answer:** `(pattern)` captures the matched part, retrievable with `group(1)`, `group(2)`; `group(0)` is the whole match. `(?:pattern)` groups without capturing, useful when you only need grouping/alternation.

**Q271. 🔴 Greedy vs non-greedy matching?**
**Answer:** Quantifiers are greedy by default — they match as much as possible. Add `?` to make them lazy. On `<b>a</b><b>b</b>`, `<.*>` matches the whole string while `<.*?>` matches `<b>`.

**Q272. 🟡 What does `re.compile()` give you?**
**Answer:** A reusable compiled pattern object with `search`, `findall`, `sub` etc. methods — cleaner and slightly faster when the same pattern is used many times.

**Q273. ➕🟡 Write a regex to validate an email / extract phone numbers.**
**Answer:**
```python
import re
re.fullmatch(r"[\w.+-]+@[\w-]+\.[\w.]+", "aman@example.com")   # match
re.findall(r"\b\d{10}\b", "call 9876543210 or 9123456780")
```
Mention that a simple regex can't validate every legal email — the real validation is sending a confirmation mail.

---

# Chapter 18 — Concurrent and Asynchronous Programming

**Q274. 🟡 Concurrency vs parallelism?**
**Answer:** Concurrency is *managing* multiple tasks over the same period (they may interleave on one core). Parallelism is *running* multiple tasks at the exact same time on multiple cores.

**Q275. 🟡 I/O-bound vs CPU-bound tasks — which tool for which?**
**Answer:** I/O-bound (waiting for network, disk, DB) → `threading`, `ThreadPoolExecutor` or `asyncio`. CPU-bound (heavy calculation) → `multiprocessing` / `ProcessPoolExecutor`.

**Q276. 🟡 Thread vs process?**
**Answer:** A thread is a lightweight unit of execution inside a process and **shares memory** with other threads. A process has its **own memory space and interpreter**. Threads are cheaper but risk race conditions; processes are heavier but give true parallelism and isolation, with communication via Queue/Pipe/shared memory.

**Q277. 🔴 What is the GIL?**
**Answer:** The Global Interpreter Lock in CPython: only **one thread executes Python bytecode at a time**, which protects the interpreter's memory management. So threads don't speed up CPU-bound Python code (but they do help I/O-bound code since the GIL is released while waiting). For CPU-bound work use multiprocessing, or native libraries like NumPy. (Newer CPython versions offer an experimental free-threaded build.)

**Q278. 🟡 What is a race condition? How do you prevent it?**
**Answer:** When multiple threads read and modify shared data at the same time and the outcome depends on timing, e.g. two threads incrementing a counter and losing an update. Prevent with a `threading.Lock`, thread-safe structures like `queue.Queue`, or by avoiding shared state.
```python
lock = threading.Lock()
with lock:
    count += 1
```

**Q279. 🟡 How do you create and run a thread?**
**Answer:**
```python
import threading
t = threading.Thread(target=work, args=(1,))
t.start()     # begin
t.join()      # wait for it to finish
```

**Q280. 🟡 Lock vs RLock vs Semaphore vs Event?**
**Answer:** `Lock` – one thread at a time. `RLock` – re-entrant; the same thread may acquire it multiple times. `Semaphore` – allows N threads at once (limit access). `Event` – one thread signals others to proceed.

**Q281. 🔴 What is a deadlock?**
**Answer:** Two or more threads wait for each other's locks forever, e.g. T1 holds A and wants B while T2 holds B and wants A. Avoid by acquiring locks in a consistent order, using timeouts, or minimising lock usage.

**Q282. 🟡 What is a daemon thread?**
**Answer:** A background thread that is killed automatically when the main program exits (`Thread(daemon=True)`). Non-daemon threads keep the program alive until they finish. Not suitable for work that needs clean shutdown.

**Q283. 🟡 `ThreadPoolExecutor` vs `ProcessPoolExecutor`?**
**Answer:** Both are in `concurrent.futures` and share the same API (`submit`, `map`). Thread pool for I/O-bound tasks, process pool for CPU-bound tasks. The process version needs the `if __name__ == "__main__":` guard and picklable arguments.

**Q284. 🟡 What is a `Future`?**
**Answer:** An object representing a result that may not be ready yet. `executor.submit()` returns a Future; use `.result()` (blocks until done), `.done()`, `.cancel()`, `.exception()`, `.add_done_callback()`. `as_completed()` yields futures as they finish.

**Q285. 🟡 What is `asyncio`? Explain `async` and `await`.**
**Answer:** A library for single-threaded concurrency using an **event loop**. `async def` defines a coroutine; calling it returns a coroutine object that doesn't run until awaited or scheduled. `await` pauses the current coroutine until the awaited thing finishes, letting the event loop run other tasks meanwhile.
```python
import asyncio
async def main():
    await asyncio.sleep(1)
    print("done")
asyncio.run(main())
```

**Q286. 🟡 What is the event loop?**
**Answer:** The scheduler at the core of asyncio. It runs coroutines/tasks and switches between them whenever one reaches an `await`. Normally you just use `asyncio.run()`.

**Q287. 🟡 `asyncio.create_task()` vs `asyncio.gather()`?**
**Answer:** `create_task` schedules a coroutine to run concurrently in the background and returns a Task. `gather(*aws)` runs several awaitables concurrently and returns their results as a list in order.
```python
results = await asyncio.gather(fetch(1), fetch(2), fetch(3))
```

**Q288. 🔴 What happens if you put blocking code (like `time.sleep`) inside an async function?**
**Answer:** It blocks the **entire event loop**, so no other task can run. Use `await asyncio.sleep()` instead, and run unavoidable blocking/CPU work in a thread or process: `await asyncio.to_thread(func)` or `loop.run_in_executor()`.

**Q289. 🟡 Threading vs multiprocessing vs asyncio — when to use each?**
**Answer:**
| | Threading | Multiprocessing | Asyncio |
|---|---|---|---|
| Unit | thread | process | coroutine/task |
| Memory | shared | separate | shared (one thread) |
| Best for | blocking I/O | CPU-bound | many non-blocking I/O ops |
| Main risk | race conditions | process overhead, IPC | blocking the event loop |

**Q290. ➕🟡 What is `queue.Queue` and why is it useful?**
**Answer:** A thread-safe FIFO queue (locking is built in). It's the standard way to pass work between producer and consumer threads without manual locks. For processes use `multiprocessing.Queue`.

**Q291. ➕🟡 What is an async context manager / `async with`?**
**Answer:** Uses `__aenter__` and `__aexit__` (which can `await`) for resources needing async setup/cleanup, such as async DB connections or HTTP sessions.

**Q292. ➕🔴 Coroutine vs generator?**
**Answer:** Both can pause and resume. Generators are driven by `next()`/`yield`; native coroutines use `async def`/`await` and are driven by an event loop. Historically, coroutines evolved from generators.

---

# Bonus Section A — Coding Round (Programs asked in almost every interview)

For each program: first say the **approach in one line**, then write the code, then mention the **time complexity**.

**C1. 🟢 Reverse a string.**
```python
def reverse(s): return s[::-1]
```
*O(n).*

**C2. 🟢 Check palindrome (ignore case and non-alphanumeric characters).**
```python
def is_palindrome(s):
    cleaned = [c.lower() for c in s if c.isalnum()]
    return cleaned == cleaned[::-1]
```

**C3. 🟢 FizzBuzz (1 to 100).**
```python
for i in range(1, 101):
    if i % 15 == 0:   print("FizzBuzz")
    elif i % 3 == 0:  print("Fizz")
    elif i % 5 == 0:  print("Buzz")
    else:             print(i)
```
Check 15 first — otherwise `Fizz` would swallow it.

**C4. 🟢 Check if a number is prime.**
```python
def is_prime(n):
    if n < 2: return False
    for i in range(2, int(n ** 0.5) + 1):
        if n % i == 0:
            return False
    return True
```
*O(√n) — only check up to the square root.*

**C5. 🟢 Fibonacci — iterative and with generator.**
```python
def fib_list(n):
    a, b, out = 0, 1, []
    for _ in range(n):
        out.append(a)
        a, b = b, a + b
    return out

def fib_gen():
    a, b = 0, 1
    while True:
        yield a
        a, b = b, a + b
```

**C6. 🟢 Factorial (loop and recursion).**
```python
import math
math.factorial(5)

def fact(n): return 1 if n <= 1 else n * fact(n - 1)
```

**C7. 🟢 Swap two numbers without a temp variable.**
```python
a, b = b, a
```

**C8. 🟢 Find the largest and second largest number.**
```python
nums = [4, 9, 1, 9, 7]
unique = sorted(set(nums))
largest, second = unique[-1], unique[-2]
```

**C9. 🟢 Count the frequency of each character / word.**
```python
from collections import Counter
Counter("banana")                       # chars
Counter("to be or not to be".split())   # words
```

**C10. 🟢 Remove duplicates from a list (keep order).**
```python
list(dict.fromkeys([3, 1, 3, 2, 1]))    # [3, 1, 2]
```

**C11. 🟡 Two Sum — find indices of two numbers adding up to a target.**
```python
def two_sum(nums, target):
    seen = {}
    for i, n in enumerate(nums):
        if target - n in seen:
            return seen[target - n], i
        seen[n] = i
```
*O(n) using a dictionary instead of O(n²) brute force.*

**C12. 🟡 Check whether two strings are anagrams.**
```python
from collections import Counter
def is_anagram(a, b): return Counter(a) == Counter(b)
```

**C13. 🟡 Flatten a nested list of any depth.**
```python
def flatten(lst):
    for item in lst:
        if isinstance(item, list):
            yield from flatten(item)
        else:
            yield item
list(flatten([1, [2, [3, 4]], 5]))   # [1, 2, 3, 4, 5]
```

**C14. 🟡 Find the first non-repeating character.**
```python
from collections import Counter
def first_unique(s):
    c = Counter(s)
    for ch in s:
        if c[ch] == 1:
            return ch
```

**C15. 🟡 Merge two sorted lists / merge two dictionaries.**
```python
import heapq
list(heapq.merge([1, 4, 7], [2, 3, 9]))
{**{"a": 1}, **{"b": 2}}      # or d1 | d2 in 3.9+
```

**C16. 🟡 Write a function to find the missing number in 1..n.**
```python
def missing(nums, n):
    return n * (n + 1) // 2 - sum(nums)
```

**C17. 🟡 Read a file and count words.**
```python
from collections import Counter
with open("data.txt", encoding="utf-8") as f:
    counts = Counter(f.read().lower().split())
print(counts.most_common(5))
```

**C18. 🟡 Binary search.**
```python
def binary_search(arr, target):
    lo, hi = 0, len(arr) - 1
    while lo <= hi:
        mid = (lo + hi) // 2
        if arr[mid] == target:  return mid
        if arr[mid] < target:   lo = mid + 1
        else:                   hi = mid - 1
    return -1
```
*O(log n); array must be sorted.*

**C19. 🟡 Implement a simple LRU cache using `OrderedDict`.**
```python
from collections import OrderedDict
class LRU:
    def __init__(self, cap): self.cap, self.d = cap, OrderedDict()
    def get(self, k):
        if k not in self.d: return -1
        self.d.move_to_end(k); return self.d[k]
    def put(self, k, v):
        self.d[k] = v; self.d.move_to_end(k)
        if len(self.d) > self.cap:
            self.d.popitem(last=False)
```

**C20. 🔴 Write a decorator that retries a function 3 times on failure.**
```python
from functools import wraps
def retry(times=3):
    def deco(func):
        @wraps(func)
        def wrapper(*a, **k):
            for attempt in range(1, times + 1):
                try:
                    return func(*a, **k)
                except Exception as e:
                    if attempt == times: raise
        return wrapper
    return deco
```

---

# Bonus Section B — "What is the output?" (Tricky questions)

Interviewers love these. Say the output, then **explain why**.

**O1.**
```python
def f(x, lst=[]):
    lst.append(x); return lst
print(f(1)); print(f(2))
```
**Output:** `[1]` then `[1, 2]`. The default list is created once at function definition and shared (mutable default trap).

**O2.**
```python
a = [1, 2, 3]
b = a
b.append(4)
print(a)
```
**Output:** `[1, 2, 3, 4]`. `b = a` copies the reference, not the list.

**O3.**
```python
print(0.1 + 0.2 == 0.3)
```
**Output:** `False`. Binary floating-point representation error; use `math.isclose`.

**O4.**
```python
x = [[0] * 2] * 2
x[0][0] = 5
print(x)
```
**Output:** `[[5, 0], [5, 0]]`. Both rows are the same list object.

**O5.**
```python
funcs = [lambda: i for i in range(3)]
print([f() for f in funcs])
```
**Output:** `[2, 2, 2]`. Late binding: `i` is looked up when called.

**O6.**
```python
print(type(1/2), type(1//2), 7//2, -7//2, 7 % -3)
```
**Output:** `<class 'float'> <class 'int'> 3 -4 -2`. Floor division rounds toward negative infinity; `%` takes the sign of the divisor.

**O7.**
```python
s = "hello"
s[0] = "H"
```
**Output:** `TypeError`. Strings are immutable.

**O8.**
```python
t = (1, [2, 3])
t[1].append(4)
print(t)
```
**Output:** `(1, [2, 3, 4])`. The tuple holds a reference to a mutable list.

**O9.**
```python
print([] == [], [] is [], None is None)
```
**Output:** `True False True`.

**O10.**
```python
print(True + True, True == 1, isinstance(True, int))
```
**Output:** `2 True True`. `bool` is a subclass of `int`.

**O11.**
```python
def g():
    try:
        return "try"
    finally:
        print("finally")
print(g())
```
**Output:** `finally` then `try`. The `finally` block runs before the function returns.

**O12.**
```python
for i in range(3):
    pass
print(i)
```
**Output:** `2`. Loop variables stay alive after the loop (no block scope).

**O13.**
```python
x = 10
def f():
    print(x)
    x = 20
f()
```
**Output:** `UnboundLocalError`. Assignment inside the function makes `x` local for the entire function.

**O14.**
```python
print({1, 2, 2, 3}, {1: "a", 1: "b"}, 1 in {1.0})
```
**Output:** `{1, 2, 3} {1: 'b'} True`. Sets drop duplicates; duplicate dict keys keep the last value; `1 == 1.0` and they hash equally.

**O15.**
```python
a = [1, 2, 3]
print(a.sort(), a.append(4), a)
```
**Output:** `None None [1, 2, 3, 4]`. In-place list methods return `None`.

**O16.**
```python
gen = (x for x in range(3))
print(list(gen), list(gen))
```
**Output:** `[0, 1, 2] []`. A generator is exhausted after one pass.

**O17.**
```python
print(any([]), all([]), bool("False"), bool(" "))
```
**Output:** `False True True True`. `all([])` is vacuously True; non-empty strings are truthy.

**O18.**
```python
d = {"a": 1}
print(d.get("b"), d.setdefault("b", 2), d)
```
**Output:** `None 2 {'a': 1, 'b': 2}`.

**O19.**
```python
class A:
    x = []
a1, a2 = A(), A()
a1.x.append(1)
print(a2.x)
```
**Output:** `[1]`. Mutable class variable shared by all instances.

**O20.**
```python
print("a" + "b" * 2, "abc"[::-1], "hello"[1:4], "hello"[-3:])
```
**Output:** `abb cba ell llo`.

---

# Bonus Section C — Scenario / Project-Based Questions

**S1. 🟡 Tell me about a Python project you worked on.**
**Answer structure:** (1) What problem it solved, (2) your role, (3) tech stack and why, (4) one hard problem and how you solved it, (5) result/learning. Keep it ~90 seconds and prepare to be asked about *any* line of code you mention.

**S2. 🟡 How do you handle errors in a production application?**
**Answer:** Catch specific exceptions, never silently swallow errors, log with context (the `logging` module, not `print`), raise custom exceptions for business rules, use `finally`/context managers for cleanup, and return meaningful error responses.

**S3. 🟡 How do you optimise slow Python code?**
**Answer:** First **measure** (`cProfile`, `timeit`) — don't guess. Then: better algorithm/data structure (set/dict lookups), avoid repeated work (`lru_cache`), use built-ins and comprehensions, generators for memory, NumPy/pandas for numerics, `asyncio`/threads for I/O, `multiprocessing` for CPU, and C extensions or Cython as a last resort.

**S4. 🟡 How do you write maintainable Python code?**
**Answer:** Follow PEP 8, meaningful names, small single-purpose functions, docstrings and type hints, unit tests (`pytest`), virtual environments with pinned dependencies, linters/formatters (`ruff`, `black`), and version control.

**S5. 🟡 How do you test Python code?**
**Answer:** `unittest` (built-in) or `pytest` (preferred): write small tests for each function, use fixtures, parametrize inputs, mock external services with `unittest.mock`, and measure coverage.

**S6. 🟡 How would you process a 10 GB log file?**
**Answer:** Don't load it into memory. Stream it line by line (or via a generator pipeline), keep only running aggregates (Counter/dict), optionally split into chunks and process them in parallel with `multiprocessing`; for tabular data use `pandas.read_csv(chunksize=...)`.

**S7. 🟡 How do you call 100 APIs quickly?**
**Answer:** The work is I/O-bound, so use `ThreadPoolExecutor` or `asyncio` with an async HTTP client (e.g. `aiohttp`/`httpx`) using `asyncio.gather` and a semaphore to limit concurrency, plus timeouts and retries.

**S8. 🟡 How do you manage dependencies and configuration?**
**Answer:** One virtual environment per project, `requirements.txt`/`pyproject.toml` with pinned versions, and secrets/config in environment variables or `.env` files (never hard-coded or committed).

---

# Bonus Section D — Rapid-Fire Round (one-line answers)

| Question | One-line answer |
|---|---|
| Is Python case-sensitive? | Yes — `Name` and `name` are different. |
| Is Python pass-by-value or reference? | Pass by object reference. |
| What is `PEP 8`? | Python's official style guide. |
| Which data types are immutable? | int, float, complex, str, bool, tuple, frozenset, None. |
| Which are mutable? | list, dict, set. |
| Is a dict ordered? | Yes, insertion order since 3.7. |
| Is a set ordered? | No. |
| Can a tuple be a dict key? | Yes, if all its items are hashable. |
| What does `//` do? | Floor division. |
| Default value of `end` in `print`? | `"\n"` |
| Default file mode in `open()`? | `"r"` (read text). |
| What does `len()` return for a dict? | Number of keys. |
| `append` vs `extend`? | One item vs each item of an iterable. |
| What is `None`? | The "no value" object of type `NoneType`. |
| What is `__init__.py`? | Marks a folder as a package. |
| What is a lambda? | Anonymous single-expression function. |
| What does `zip` do? | Pairs items from iterables; stops at the shortest. |
| What is `enumerate` for? | Gives index + value in loops. |
| `is` vs `==`? | Identity vs value equality. |
| Shallow vs deep copy? | Shallow shares nested objects; deep copies everything. |
| What is GIL? | CPython lock allowing one thread to run bytecode at a time. |
| Best tool for CPU-bound work? | `multiprocessing` / `ProcessPoolExecutor`. |
| Best tool for I/O-bound work? | `threading` or `asyncio`. |
| What does `yield` do? | Pauses a function and returns a value — makes a generator. |
| What does `with` do? | Calls a context manager's setup and guaranteed cleanup. |
| What is `self`? | Reference to the current instance. |
| What is `cls`? | Reference to the class in a classmethod. |
| What is MRO? | Method search order in inheritance (C3 linearization). |
| What is a dataclass? | Auto-generates `__init__`, `__repr__`, `__eq__`. |
| What is `__name__ == "__main__"`? | True when the file is run directly. |
| What is `*args` / `**kwargs`? | Tuple of extra positionals / dict of extra keywords. |

---

# Bonus Section E — Top 25 Most Frequently Asked (revise these the night before)

1. Mutable vs immutable (examples + why it matters)
2. List vs tuple vs set vs dict
3. `is` vs `==`
4. Shallow copy vs deep copy
5. `*args` and `**kwargs`
6. Mutable default argument trap
7. Decorators (with `wraps`, with arguments)
8. Generators and `yield` (vs `return`, vs list)
9. Iterator vs iterable
10. List comprehension / dict comprehension
11. `__init__`, `self`, class vs instance variables
12. Inheritance, MRO, `super()`
13. Polymorphism, duck typing, method overriding
14. Encapsulation in Python (`_x`, `__x`, `@property`)
15. `@classmethod` vs `@staticmethod` vs instance method
16. `__str__` vs `__repr__`; other dunder methods
17. Exception handling: `try/except/else/finally`, custom exceptions
18. `with` statement and context managers
19. LEGB, `global`, `nonlocal`
20. Closures and lambda
21. GIL, threading vs multiprocessing vs asyncio
22. How a dictionary works internally (hash table)
23. Python memory management: reference counting + garbage collector
24. `if __name__ == "__main__":`
25. Time complexity of list/dict/set operations

**One last extra (frequently asked, not in notes):**

**Q293. ➕🔴 How does Python manage memory? What is garbage collection?**
**Answer:** CPython uses a private heap and **reference counting**: every object tracks how many references point to it, and when the count hits zero the memory is freed immediately. Because reference counting can't free *cyclic references* (A refers to B and B refers to A), Python also has a **cyclic garbage collector** (the `gc` module) that detects and cleans such cycles, organised in generations. You can inspect counts with `sys.getrefcount(obj)`.

**Q294. ➕🟡 What are `*` and `**` when *calling* a function (unpacking)?**
**Answer:** `f(*[1, 2, 3])` unpacks a list/tuple into positional arguments; `f(**{"a": 1, "b": 2})` unpacks a dict into keyword arguments. Also used to merge: `[*a, *b]`, `{**d1, **d2}`.

**Q295. ➕🟡 What is the difference between `copy`, `deepcopy` and assignment for a dictionary containing a list?**
**Answer:** Assignment — same object. `d.copy()` — new dict but the inner list is shared. `copy.deepcopy(d)` — fully independent.

**Q296. ➕🟡 What are Python's `logging` levels, and why prefer logging over `print`?**
**Answer:** `DEBUG < INFO < WARNING < ERROR < CRITICAL`. Logging supports levels, timestamps, formats, files/handlers and can be configured without changing code; `print` can't be filtered or routed.

**Q297. ➕🟡 What is the difference between `Exception` and `BaseException`?**
**Answer:** `BaseException` is the root of all exceptions including `SystemExit` and `KeyboardInterrupt`; `Exception` is the base for normal program errors. Catch `Exception` (or something narrower), not `BaseException`.

**Q298. ➕🟡 What are type hints and `Optional`?**
**Answer:** Annotations like `def f(x: int) -> str` and `Optional[int]` (or `int | None` in 3.10+) document types for readers and static checkers like `mypy`; they are not enforced at runtime.

**Q299. ➕🔴 What is a descriptor?**
**Answer:** An object that defines `__get__`, `__set__` or `__delete__` and controls attribute access when stored as a class attribute. `property`, `classmethod` and `staticmethod` are implemented with descriptors.

**Q300. ➕🟡 Does order matter when comparing lists, sets and dicts with `==`?**
**Answer:** For lists and tuples, yes — elements are compared position by position, so `[1, 2] != [2, 1]`. For sets and dicts, no — `{1, 2} == {2, 1}` and `{"a": 1, "b": 2} == {"b": 2, "a": 1}` are both True. (`OrderedDict` is the exception: two `OrderedDict`s compare order too.)

---

## Final Interview Tips

- **Think aloud** when solving a problem — interviewers grade the process.
- **Clarify the question** before coding ("Can the list be empty? Are numbers unique?").
- Start with the **simple/brute-force** idea, then improve and state the complexity.
- Know **your own project** inside out; *every* statement on your resume is fair game.
- Prefer **built-ins and standard library** (`Counter`, `defaultdict`, `enumerate`, `zip`) — it shows Python fluency.
- If you make a mistake, say so and fix it calmly. Honesty beats bluffing.

*Good luck!*
