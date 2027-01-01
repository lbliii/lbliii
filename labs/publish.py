"""Compile Plume pages inside the portfolio shell and publish their local assets."""
from pathlib import Path
import json
import shutil
import subprocess
from zipfile import ZipFile, ZIP_DEFLATED

from plume import Page
from .catalog import BASE, LABS
from .comparisons import CASES, Comparison
from .studies import DATA, STUDIES, OBSERVATIONS, paired_charts

ROOT = Path(__file__).parent
GALLERY = "python-developer-tools"
REPORTS = "python-benchmarks"

def render(template, **context):
    if template == "list":
        context["count"] = str(len(context["cards"]))
        context["pairs"] = [
            dict(name=LABS[key].name, slug=LABS[key].slug, question=pair.question)
            for key, pair in CASES.items()
        ] if context["search"] else []
    data = []
    for name, value in context.items():
        kind = {"steps":"list[str]", "cards":"list[Card]", "pairs":"list[Pair]", "rows":"list[Row]", "repeat":"list[Row]"}.get(name,"str")
        def encode(v):
            if isinstance(v, dict):
                return "{" + ", ".join(f"{k} = {encode(x)}" for k, x in v.items()) + "}"
            if isinstance(v, list):
                return "[" + ", ".join(encode(x) for x in v) + "]"
            return json.dumps(v,ensure_ascii=False)
        data.append(f'[{name}]\ntype = "{kind}"\nvalue = {encode(value)}')
    text = (ROOT / (template + ".plume")).read_text().replace("# FIELDS","\n".join(data))
    return Page.from_string(text).render()

def prepare(page, templates):
    view = templates / "views/doc.html"
    branches = []
    def add(slug, title, description, html):
        page(slug, title, description, "")
        path = f"lab-{slug}.html"
        (templates / path).write_text("{% raw %}" + html + "{% endraw %}")
        branches.append('{% elif node.slug == "'+slug+'" %}\n  {% include "'+path+'" %}\n')
    cards = []
    for key, lab in LABS.items():
        guide = lab.guide if lab.guide.startswith("https:") else BASE + lab.guide
        case = CASES.get(key)
        pair = {f"pair_{field}": getattr(case, field, "") for field in Comparison.__annotations__}
        if case and not case.guide.startswith("https:"):
            pair["pair_guide"] = BASE + case.guide
        add(lab.slug, lab.title, lab.question+" "+lab.task, render(
            "tool", key=key, name=lab.name, heading=lab.title, question=lab.question,
            task=lab.task, steps=list(lab.steps), finding=lab.finding, limit=lab.limit,
            guide=guide, follow=lab.follow, study=lab.study, **pair))
        cards.append(dict(name=lab.name,slug=lab.slug,heading=lab.title,summary=lab.question))
    title = "Python developer tools and examples"
    intro = "Start with a question, try the sample in your browser and download the small Python project behind it."
    add(GALLERY,title,intro,render("list",heading=title,intro=intro,other=REPORTS,
                                  cross="Read the benchmarks",search="yes",cards=cards))
    cards = []
    for slug, s in STUDIES.items():
        machine = (f"Recorded on macOS (Darwin {DATA['release']}, {DATA['machine']}, "
                   f"{DATA['cores']} physical cores) with CPython {DATA['python']}t.")
        packages = " · ".join(f"{k} {v}" for k,v in DATA["packages"].items())
        first, repeat = paired_charts(slug)
        add(slug,s.title,s.description,render(
            "study", heading=s.title, date=DATA["utc"][:10], lead=s.lead, unit=s.unit,
            rows=first, repeat=repeat, observation=OBSERVATIONS[slug], machine=machine, packages=packages, method=s.method,
            limit=s.limit, ref=s.ref, reference=s.reference, lab=LABS[s.lab].slug, prompt=s.prompt))
        cards.append(dict(name=LABS[s.lab].name if s.lab!="patitas" else "Python 3.14t",
                          slug=slug,heading=s.title,summary=s.description))
    title = "Python benchmarks with source and raw data"
    intro = "How much memory does a second worker cost? When does a second thread help? Compare two runs on one machine, then try the same workloads on yours."
    add(REPORTS,title,intro,render("list",heading=title,intro=intro,other=GALLERY,
                                   cross="Try the examples",search="",cards=cards))
    view.write_text(view.read_text().replace("{% else %}", "".join(branches)+"{% else %}",1))

def assets(output, *, offline=False):
    target = output / "assets/labs"
    target.mkdir(exist_ok=True)
    command = ["node", "bundle.mjs", str(target)]
    if offline:
        command.append("--offline")
    subprocess.run(command, cwd=ROOT, check=True)
    for key, lab in LABS.items():
        folder = ROOT / "examples" / key
        with ZipFile(target / (key+".zip"), "w", ZIP_DEFLATED) as archive:
            for path in sorted(folder.rglob("*")):
                if path.is_file() and not any(s.startswith((".", "__")) for s in path.relative_to(folder).parts):
                    archive.write(path,path.relative_to(folder))
    with ZipFile(target/"benchmarks.zip","w",ZIP_DEFLATED) as archive:
        for path in ["run.py","health.py","README.md"]:
            archive.write(ROOT/"research"/path,path)
    for source in ("results.json", "repeat.json"):
        shutil.copy(ROOT / "research" / source, target)

def decorate(html, *, offline=False):
    if 'id="page-root" class="lab' not in html:
        return html
    html = html.replace("</head>",'<link rel="stylesheet" href="/lbliii/assets/lab.css"></head>',1)
    if 'data-lab=' in html or "data-filter" in html:
        mode = "defer" if offline else 'type="module"'
        html = html.replace("</body>", f'<script {mode} src="/lbliii/assets/labs/main.js"></script></body>')
    return html
