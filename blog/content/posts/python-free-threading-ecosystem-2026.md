---
type: blog
title: "Is your Python app actually running without the GIL?"
date: '2026-03-11'
tags:
- python
- free-threading
- nogil
- b-stack
- ecosystem
category: technology
description: "A two-minute check for the difference between installing free-threaded Python and running your application with the lock disabled."
keywords:
- Python free threading 2026
- Python NoGIL
- PEP 703
params:
  voice: archive
  author: lbliii
---

I’d change one thing about the original version of this post. It tried to give you a list of packages that were ready for free-threaded Python. Your lockfile is a much better list to start with.

The global interpreter lock, or GIL, usually lets one thread at a time execute Python code in a CPython process. A free-threaded build can run with that lock on **or** off.

```figure
title: Three questions about one running program
steps:
  - [code, The build, "Does this interpreter support free threading?"]
  - [stack, The imports, "Is the GIL still off after the app loads?"]
  - [clock, The workload, "Does your real job finish sooner?"]
```

## Check before and after startup

Save this as `check_gil.py`. Substitute the imports your server actually uses. For this first check, leave the GIL setting up to the interpreter. On macOS or Linux you can run `env -u PYTHON_GIL python check_gil.py` in your free-threaded environment.

```python
import importlib
import sys
import sysconfig

print("Free-threaded build:",
      sysconfig.get_config_var("Py_GIL_DISABLED") == 1)
print("GIL at startup:", sys._is_gil_enabled())

for name in ("patitas", "kida", "chirp"):
    importlib.import_module(name)
    print(name, "GIL enabled:", sys._is_gil_enabled())
```

On a free-threaded build, I want `True` on the first line and `False` for each GIL reading. I’d check again after a real request. Some applications load an image library only when the first image arrives.

If the answer changes, look at the warning and the dependencies that loaded in that step. A compiled extension that hasn’t declared support can turn the lock back on. The package you imported may simply be the one that brought it along.

## What the check can’t tell you

Forcing `PYTHON_GIL=0` can mask that automatic change. It doesn’t make an incompatible extension safe. Even a clean run leaves two questions open. Are the results correct under contention? Is the work large enough to make parallel execution worthwhile?

I’d keep the answers beside the interpreter version and the dependency lockfile so the next upgrade has something to compare against.

[Choose threads or processes for an ASGI app](https://lbliii.github.io/pounce/docs/deployment/workers/) · [Trace shared and request-local state through the Bengal stack](/posts/how-the-bengal-stack-uses-free-threading/)

[Python’s runtime guide](https://docs.python.org/3.14/howto/free-threading-python.html) · [Extension support](https://docs.python.org/3.14/howto/free-threading-extensions.html) · [Package tracker](https://py-free-threading.github.io/tracking/)
