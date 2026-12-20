"""Reading notes for two runs. Chart values come from the recorded JSON files."""
from dataclasses import dataclass
from statistics import median
from pathlib import Path
import json

DATA = json.loads(Path(__file__).with_name("research").joinpath("results.json").read_text())

REPEAT = json.loads(Path(__file__).with_name("research").joinpath("repeat.json").read_text())

@dataclass(frozen=True)
class Study:
    title: str
    description: str
    lead: str
    unit: str
    rows: list
    method: str
    limit: str
    lab: str
    prompt: str
    ref: str
    reference: str

def memory(data=DATA):
    for n in [1, 2]:
        for name in ("uvicorn", "pounce"):
            runs = [x for x in data["memory"] if x["workers"] == n and x["server"] == name]
            yield (f"{name.title()} · {n} worker" + ("s" if n > 1 else ""),
                   [x["rss_mib"] for x in runs])

def times(names, both=False, data=DATA):
    for name in names:
        for run in data["runs"]:
            if run["gil"] and not both:
                continue
            for threads in ([1, 2] if both else [1]):
                label = name
                if both:
                    state = "on" if run["gil"] else "off"
                    label += f" · GIL {state} · {threads} thread" + ("s" if threads > 1 else "")
                yield label, [s["us_per_call"] for s in run["samples"]
                              if s["engine"] == name and s["threads"] == threads]

def charts(rows, ceiling=None):
    ceiling=ceiling or max(median(values) for label, values in rows)
    return [dict(label=label, value=f"{median(values):,.2f}", low=f"{min(values):,.2f}",
                 high=f"{max(values):,.2f}", width=round(100*median(values)/ceiling,2))
            for label,values in rows]

STUDIES = {
    "uvicorn-pounce-memory": Study(
        "Uvicorn vs Pounce worker memory",
        "Measure one ASGI application with one and two workers on Python 3.14t. See how summed RSS changes when the workers share a process.",
        "Uvicorn had the smaller footprint with one worker. At two workers, Pounce stayed in one process. Uvicorn’s process tree grew to four processes, including helpers. That reversed the order in this sample.",
        "MiB of summed resident memory", list(memory()),
        "Start each server three times per worker count on a fresh loopback port. Hit the same health endpoint until every worker has responded, then make 24 more requests. After 300 ms, sum the RSS of the parent and its descendants. The handler returns process and thread IDs so we can count distinct responders. The GIL was off.",
        "Shared pages can count more than once in summed RSS. These readings describe a small warm app on macOS. They do not measure unique physical memory, peak load, startup speed or throughput. Repeat with your application and its actual process model.",
        "pounce","Check how many pools fit during a rollout",
        "https://psutil.readthedocs.io/en/latest/#psutil.Process.memory_info", "How psutil reports memory"),
    "jinja-kida-rendering": Study(
        "Jinja2 vs Kida template rendering",
        "Compare warm renders of the same 50 list items and see what each engine does with a missing template name.",
        "Kida finished this small loop in less time. A more visible difference appeared when a variable was missing. Kida raised UndefinedError. Jinja2 rendered the missing value without raising under its default undefined policy.",
        "Microseconds per render", list(times(["Jinja2","Kida"])),
        "Compile once, then render the same 50 plain labels as HTML list items. Check the complete string against the expected HTML. Use one executor thread with the GIL off. Warm up before each of five batches of 1,600 renders. Separately, render a bare reference to a missing name in each engine.",
        "No template loading, escaping-heavy data, inheritance or network I/O is timed. The error check uses default undefined handling. Jinja2 users can enable StrictUndefined to raise on this case. The timing says nothing about compile-time validation.",
        "kida","Inspect inputs before changing a template",
        "https://jinja.palletsprojects.com/en/stable/api/#jinja2.StrictUndefined", "Jinja’s undefined policies"),
    "pygments-rosettes-highlighting": Study(
        "Pygments vs Rosettes on Python source",
        "Time HTML highlighting on one ASGI handler with Rosettes and Pygments and verify that both preserve the original Python text.",
        "Rosettes produced the fragment in less time on this handler. The decoded text agreed. Matching text leaves a second question for a site owner. Will the existing stylesheet match the new spans?",
        "Microseconds per fragment",list(times(["Pygments","Rosettes"])),
        "Highlight the source of the same health handler used in the server experiment. Reuse a Pygments PythonLexer and HtmlFormatter. Ask Rosettes for Pygments classes. Strip markup and compare decoded text after trimming outer whitespace. Time five warmed batches of 100 calls with one thread and the GIL off.",
        "This covers one short Python function. Output wrappers and token classes differ. An equivalent text check does not prove token accuracy, a visual match or faster full-site builds. Test your mix of languages and block lengths.",
        "rosettes","Compare class styles on three snippets",
        "https://pygments.org/docs/formatters/#HtmlFormatter", "Pygments HTML formatting"),
    "python-free-threading": Study(
        "Python 3.14 free-threading benchmark",
        "Compare one and two threads with and without the GIL on the same Python build. Measure Markdown parsing, rendering and syntax highlighting.",
        "In the first run, adding a second thread reduced elapsed time per item for Patitas and Kida with the GIL off. Rosettes took longer on this short input. The repeat reversed the Rosettes result, so the first run alone cannot tell us whether a second thread helps this workload.",
        "Microseconds per item",list(times(["Patitas","Kida","Rosettes"], True)),
        "Use fresh Python 3.14t processes, first with PYTHON_GIL=0 and then with PYTHON_GIL=1. Check the runtime flag in each. Divide a fixed batch evenly across one or two executor threads. Measure elapsed time including scheduling and divide by total operations. Each row shows five warmed samples. Batches contain 200 parses of eight Markdown sections, 1,600 list renders or 100 Python highlights.",
        "Compare rows for the same task. These are throughput measurements expressed as time per item. They cannot predict individual request latency. The order of GIL modes and thread counts was fixed. CPU scheduling, warm caches and other processes can affect these short runs. Both modes use the free-threaded interpreter build.",
        "patitas","Inspect a Markdown document tree",
        "https://docs.python.org/3/howto/free-threading-python.html", "Python’s free-threading guide"),
}


def paired_charts(slug):
    first = STUDIES[slug].rows
    if slug == "uvicorn-pounce-memory":
        repeat = list(memory(REPEAT))
    elif slug == "python-free-threading":
        repeat = list(times(["Patitas", "Kida", "Rosettes"], True, REPEAT))
    else:
        repeat = list(times([name for name, _ in first], data=REPEAT))
    if [name for name, _ in first] != [name for name, _ in repeat]:
        raise ValueError("Incompatible workload labels")
    scale = max(median(values) for _, values in first + repeat)
    return charts(first, scale), charts(repeat, scale)


OBSERVATIONS = {
    "uvicorn-pounce-memory": "The ordering held. Uvicorn used less summed RSS at one worker and Pounce used less at two. The second two-worker medians were 131.12 MiB and 50.50 MiB respectively.",
    "jinja-kida-rendering": "Both engines ran faster the second time. The ordering and the missing-name behavior held. The difference in rendering time narrowed considerably. A fixed speedup claim would hide that variation.",
    "pygments-rosettes-highlighting": "The second run still favored Rosettes on this handler, but both times fell substantially. Changing languages or the shape of the code is a useful next experiment.",
    "python-free-threading": "With the GIL off, Rosettes went from about 87 to 77 microseconds per item with two threads in the repeat. It had slowed down in the first run. Patitas and Kida improved with a second thread in both GIL-off runs, by different amounts.",
}
