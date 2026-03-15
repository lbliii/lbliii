# lbliii Blog Content Briefs

Content briefs for the 8 new posts per the lbliii Blog Content Plan.

---

## 1. Best Python Static Site Generators for 2026 — A Builder's Take

**Target keywords:** best Python static site generator 2026, Python SSG

**Word count:** 1200–1500

**Internal links:** Bengal, Pelican, MkDocs, bengal-free-threading-architecture, the-vertical-stack-thesis

**Outline:**
- H2: TL;DR (comparison table: Bengal, Pelican, MkDocs, Sphinx, Logya — build speed, free-threading, use case)
- H2: The landscape in 2026
- H3: Pelican — mature, plugin-rich
- H3: MkDocs — docs-first
- H3: Sphinx — API docs heavyweight
- H3: Bengal — free-threading, incremental
- H2: When to choose which
- H2: The builder's take (opinionated recommendation)

---

## 2. The Python Free-Threading Ecosystem in 2026 — Who's Ready for NoGIL

**Target keywords:** Python free threading 2026, Python NoGIL, PEP 703

**Word count:** 1000–1200

**Internal links:** All 6 free-threading series posts, building-for-a-world-that-doesnt-exist-yet

**Outline:**
- H2: TL;DR (PEP 703/779 status, b-stack readiness)
- H2: Where we are in 2026
- H3: PEP 703 and PEP 779 — the roadmap
- H2: Who declares _Py_mod_gil = 0
- H3: The b-stack (Bengal, Chirp, Kida, Patitas, Rosettes, Pounce)
- H3: What's still blocking
- H2: The ecosystem gap (link to building-for-a-world)
- H2: How to check your stack

---

## 3. Bengal vs Pelican vs MkDocs — Python Static Site Generators Compared

**Target keywords:** Bengal vs Pelican, Python static site generator, Pelican alternative

**Word count:** 1500–1800

**Internal links:** bengal-free-threading-architecture, best-python-ssgs-2026 (Phase 1)

**Outline:**
- H2: TL;DR (comparison table)
- H2: Build speed and parallelism
- H2: Content model (Markdown, front matter, sections)
- H2: Templating (Kida vs Jinja2)
- H2: Incremental builds
- H2: When to choose Bengal
- H2: When to choose Pelican or MkDocs instead

---

## 4. Chirp vs Flask vs FastAPI — When Free-Threading Matters

**Target keywords:** Flask alternative, FastAPI vs, Python web framework 2026

**Word count:** 1200–1500

**Internal links:** chirp-free-threading-web-framework, chirp-type-driven-responses

**Outline:**
- H2: TL;DR (comparison table)
- H2: The concurrency model
- H3: Flask — WSGI, process-based
- H3: FastAPI — async, process-based
- H3: Chirp — sync, thread-based on 3.14t
- H2: When free-threading matters
- H2: When it doesn't
- H2: Type-driven responses (Chirp differentiator)

---

## 5. Kida vs Jinja2 — A Template Engine Built for Parallel Renders

**Target keywords:** Jinja2 alternative, Python template engine

**Word count:** 1000–1200

**Internal links:** kida-free-threading-template-engine, kida-static-analysis-templates

**Outline:**
- H2: TL;DR (comparison table)
- H2: Shared state and the GIL
- H2: Copy-on-write vs mutable globals
- H2: Static analysis (Kida differentiator)
- H2: When to use Jinja2
- H2: When to use Kida

---

## 6. How to Build a Static Site with Free-Threaded Python (Bengal + 3.14t)

**Target keywords:** how to Python static site, Python 3.14, Bengal tutorial

**Word count:** 800–1000

**Internal links:** bengal-free-threading-architecture, Bengal docs

**Outline:**
- H2: Prerequisites (uv, Python 3.14t)
- H2: Create a Bengal site
- H2: Add content
- H2: Run the dev server
- H2: Build for production
- H2: Why free-threading matters here

---

## 7. How to Migrate a Pelican or MkDocs Site to Bengal

**Target keywords:** migrate Pelican, MkDocs to Bengal

**Word count:** 1000–1200

**Internal links:** bengal-vs-pelican-vs-mkdocs (Phase 2), Bengal docs

**Outline:**
- H2: TL;DR (migration checklist)
- H2: Content mapping (Pelican/MkDocs structure → Bengal)
- H2: Front matter and metadata
- H2: Templates (Jinja2 → Kida)
- H2: Config and theme
- H2: Common gotchas

---

## 8. Why We Wrote Our Own Markdown Parser (And When You Shouldn't)

**Target keywords:** Python markdown parser, Patitas

**Word count:** 800–1000

**Internal links:** patitas-free-threading-markdown-parser, the-vertical-stack-thesis

**Outline:**
- H2: The regex problem (ReDoS)
- H2: O(n) and parallel parsing
- H2: Why Patitas exists
- H2: When you should use markdown or mistletoe instead
- H2: The vertical stack payoff
