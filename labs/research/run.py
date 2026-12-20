# /// script
# requires-python = ">=3.14,<3.15"
# dependencies = [
#   "bengal-pounce==0.11.2", "uvicorn==0.58.0", "psutil==7.2.2",
#   "jinja2==3.1.6", "kida-templates==0.16.1", "pygments==2.21.0",
#   "rosettes==0.2.1", "patitas==0.7.0"
# ]
# ///
"""Reproduce with uv run --python 3.14t run.py. Results go to the current folder."""
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime, timezone
from html import unescape
from importlib.metadata import version
from pathlib import Path
import json
import os
import platform
import re
import signal
import socket
import subprocess
import sys
import sysconfig
import time
import urllib.request

import psutil

HERE = Path(__file__).resolve().parent
REPEATS = 5

def memory(server, count):
    with socket.socket() as sock:
        sock.bind(("127.0.0.1", 0))
        port = sock.getsockname()[1]
    cmd = [sys.executable, "-m", server]
    cmd += ["serve", "--app"] if server == "pounce" else []
    cmd += ["health:app", "--host", "127.0.0.1", "--port", str(port), "--workers", str(count)]
    proc = subprocess.Popen(cmd, cwd=HERE, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL,
                            start_new_session=True)
    try:
        seen = set()
        deadline = time.monotonic() + 20
        while len(seen) < count:
            if proc.poll() is not None or time.monotonic() > deadline:
                raise RuntimeError((server, count, len(seen), proc.poll()))
            try:
                with urllib.request.urlopen(f"http://127.0.0.1:{port}/", timeout=2) as resp:
                    seen.add(resp.read())
            except OSError:
                time.sleep(.05)
                continue
            time.sleep(.015)
        for _ in range(24):
            with urllib.request.urlopen(f"http://127.0.0.1:{port}/", timeout=2) as resp:
                seen.add(resp.read())
        time.sleep(.3)
        root = psutil.Process(proc.pid)
        tree = [root, *root.children(recursive=True)]
        return dict(server=server, workers=count, responders=len(seen), processes=len(tree),
                    rss_mib=round(sum(p.memory_info().rss for p in tree) / 2**20, 3))
    finally:
        if proc.poll() is None:
            proc.terminate()
        try:
            proc.wait(8)
        except subprocess.TimeoutExpired:
            os.killpg(proc.pid, signal.SIGKILL)
            proc.wait()

def timings():
    from jinja2 import Environment as Jinja
    from kida import Environment as Kida
    from patitas import parse
    from pygments import highlight as paint
    from pygments.lexers import PythonLexer
    from pygments.formatters import HtmlFormatter
    from rosettes import highlight
    from health import app
    import inspect
    assert app
    code = inspect.getsource(app)
    source = "{% for row in rows %}<li>{{ row }}</li>{% endfor %}"
    rows = [f"Entry {n}" for n in range(50)]
    template = {}
    errors = {}
    for label, engine in (("Jinja2", Jinja(autoescape=True)), ("Kida", Kida())):
        template[label] = engine.from_string(source)
        try:
            engine.from_string("{{ misspelled }}").render()
        except Exception as exc:
            errors[label] = type(exc).__name__
        else:
            errors[label] = "Rendered without raising"
    lexer, fmt = PythonLexer(), HtmlFormatter()
    md = "# Notes\n\n" + ("## A heading\n\nRead **this** [entry](/entry).\n\n" * 8)
    cases = {
        "Jinja2": (lambda: template["Jinja2"].render(rows=rows), 1600),
        "Kida": (lambda: template["Kida"].render(rows=rows), 1600),
        "Pygments": (lambda: paint(code, lexer, fmt), 100),
        "Rosettes": (lambda: highlight(code, "python", css_class_style="pygments"), 100),
        "Patitas": (lambda: parse(md), 200),
    }
    assert cases["Jinja2"][0]() == cases["Kida"][0]() == "".join(f"<li>{r}</li>" for r in rows)
    for key in ("Pygments", "Rosettes"):
        assert unescape(re.sub("<[^>]+>", "", cases[key][0]())).strip() == code.strip()
    samples = []
    for threads in (1, 2):
        with ThreadPoolExecutor(max_workers=threads) as pool:
            for i in range(REPEATS):
                order = list(cases)
                for key in order[i:] + order[:i]:
                    fn, calls = cases[key]
                    def batch(n):
                        for _ in range(n):
                            fn()
                    list(pool.map(batch, [4] * threads))
                    start = time.perf_counter_ns()
                    list(pool.map(batch, [calls // threads] * threads))
                    samples.append(dict(engine=key, threads=threads, calls=calls,
                                        us_per_call=round((time.perf_counter_ns()-start)/calls/1000,3)))
    return dict(gil=sys._is_gil_enabled(), samples=samples, missing_name=errors)

def main():
    if not sysconfig.get_config_var("Py_GIL_DISABLED"):
        sys.exit("Select a free-threaded Python 3.14t build.")
    if "--time" in sys.argv:
        print(json.dumps(timings()))
        return
    if sys._is_gil_enabled() or os.name != "posix":
        sys.exit("Use PYTHON_GIL=0 on macOS or Linux.")
    data = dict(utc=datetime.now(timezone.utc).isoformat(), python=platform.python_version(),
                system=platform.system(), release=platform.release(), machine=platform.machine(),
                cores=psutil.cpu_count(logical=False),
                packages={k: version(k) for k in ["psutil","uvicorn","bengal-pounce","jinja2",
                          "kida-templates","pygments","rosettes","patitas"]}, memory=[], runs=[])
    for i in range(3):
        for count in (1, 2):
            pair = ["uvicorn","pounce"]
            for name in pair if i % 2 == 0 else reversed(pair):
                sample = memory(name, count)
                print(sample, flush=True)
                data["memory"].append(sample)
    for gil in ("0", "1"):
        result = json.loads(subprocess.check_output([sys.executable, __file__, "--time"],
                            env={**os.environ, "PYTHON_GIL":gil}))
        assert int(result["gil"]) == int(gil)
        data["runs"].append(result)
    Path("results.json").write_text(json.dumps(data, indent=2) + "\n")

if __name__ == "__main__":
    main()
