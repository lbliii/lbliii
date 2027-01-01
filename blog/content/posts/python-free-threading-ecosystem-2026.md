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
  author: lbliii
---

The global interpreter lock, or GIL, usually lets one thread at a time execute Python code in a CPython process. A free-threaded build can run with that lock on **or** off. Before trusting any compatibility table, check your own lockfile and running process.

```figure
title: Three questions about one running program
steps:
  - [code, The build, "Does this interpreter support free threading?"]
  - [stack, The imports, "Is the GIL still off after the app loads?"]
  - [clock, The workload, "Does your real job finish sooner?"]
```

## Check before and after startup

Substitute the imports your server actually uses in the script below. For this first check, leave the GIL setting up to the interpreter: on macOS or Linux, run it with `env -u PYTHON_GIL python` in your free-threaded environment.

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

On a free-threaded build, you want `True` on the first line and `False` for each GIL reading. Check again after a real request, since some applications import an image or crypto library only when the first request arrives.

If the answer flips to `True`, inspect the warning and the dependencies loaded in that step. A compiled extension that has not declared free-threading support turns the lock back on, and the package you imported may simply be the one that pulled it in.

## What the check cannot tell you

Forcing `PYTHON_GIL=0` masks that automatic switch without making an incompatible extension safe. Even a clean run leaves two questions open: are the results correct under contention, and is the work large enough to make parallel execution worthwhile?

Keep the answers beside the interpreter version and the dependency lockfile so the next upgrade has a clear baseline.

[Choose threads or processes for an ASGI app](https://lbliii.github.io/pounce/docs/deployment/workers/) · [Trace shared and request-local state through the stack](/posts/how-the-bengal-stack-uses-free-threading/)

[Python's runtime guide](https://docs.python.org/3.14/howto/free-threading-python.html) · [Extension support](https://docs.python.org/3.14/howto/free-threading-extensions.html) · [Package tracker](https://py-free-threading.github.io/tracking/)
