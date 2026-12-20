---
title: "Troubleshoot Python web apps from template to deployment"
description: "Diagnose Jinja template errors, htmx cache mix-ups, worker connection limits, missing HTTP/3 replies and PyInstaller data files."
---

A search page works locally. After deployment one visitor sees just the results, another sees a broken link, and a third gets no response at all. Before changing the server, save the URL and the HTML you actually received. They tell you where to start.

```text
Did the request return HTML?
├─ Yes → inspect the template, link name and response headers
└─ No  → check worker capacity and delivery
```

## The template fails or shows the wrong count

If an include raises `TemplateNotFound`, move a page and its badge together. [Check where Jinja looks for the badge](https://lbliii.github.io/kida/docs/tutorials/refactor-safe-templates/#why-jinja2-cannot-find-a-template-in-the-same-folder). If the badge renders but always says zero, [trace the assignment out of the loop](https://lbliii.github.io/kida/docs/syntax/control-flow/#why-a-jinja2-loop-counter-resets). Keep the two expected outputs as tests when [moving from Jinja to Kida](https://lbliii.github.io/kida/docs/tutorials/migrate-from-jinja2/).

## The screenshot matches but a link test fails

Inspect the link’s accessible name. A shared header can change that name on two pages without moving a pixel. [Review the same edit on both routes with Plume](https://lbliii.github.io/plume/docs/review/#why-a-screenshot-misses-an-accessible-name-change). Check both destinations before accepting the draft.

## A direct visit loses the search form

Open the results URL in a fresh tab. Compare that response to a request carrying `HX-Request`. If only the public server returns the same fragment twice, [check the cache and the two response headers](https://lbliii.github.io/chirp/docs/get-started/search/#why-the-search-form-disappears-behind-a-cache). Keep both requests when [porting a Flask view to Chirp](https://lbliii.github.io/chirp/docs/tutorials/coming-from-flask/).

## Requests stall during a rollout

If the database runs out of connections while old and new workers overlap, [calculate the peak pool size](https://lbliii.github.io/pounce/docs/deployment/workers/#how-many-database-connections-can-the-workers-open) before adding workers. When [trying Pounce alongside Uvicorn](https://lbliii.github.io/pounce/docs/tutorials/migrate-from-uvicorn/), start with the same read-only route on both ports.

If you own the HTTP/3 transport and the server already produced the response, [follow a reply through the Zoomies queue](https://lbliii.github.io/zoomies/docs/tutorials/client-server/#why-the-http3-client-gets-no-response). A diagnostic read can take the very packets you meant to deliver.

## It only fails after packaging for macOS

Look for the missing file in the PyInstaller plan. If it’s present, check which directory the app reads from when launched in Finder. [Compare two Perch build plans](https://lbliii.github.io/chirp/docs/quality/deployment/desktop/#why-pyinstaller-cannot-find-a-data-file) before rebuilding the app.

For missing content in the generated page itself, [check the documentation build](/python-docs-troubleshooting/).

[Try the Python tools and examples](/python-developer-tools/) or [inspect the benchmark data](/python-benchmarks/).
