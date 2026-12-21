---
title: "Troubleshoot Python web apps from template to deployment"
description: "Diagnose Jinja template errors, htmx cache mix-ups, worker connection limits, missing HTTP/3 replies and PyInstaller data files."
---

Open the browser’s Network panel and inspect the first request that looks wrong. If it returns only a list where you expected a page, [compare the page and fragment cache keys](/htmx-cache-debugger/). If a response arrives all at once, [compare the app, proxy and client timing](/asgi-streaming-debugger/).

```text
Did the request return HTML?
├─ Yes → inspect the template, link name and response headers
└─ No  → check worker capacity and delivery
```

## A greeting works in an include but goes blank after an import

Try passing the name as an argument. If the greeting comes back, the
template loaded and the missing piece was the caller’s data.
[Follow one value through a Jinja macro and a Kida function](https://lbliii.github.io/kida/docs/syntax/functions/#why-does-a-jinja2-import-lose-a-variable).

## The template fails or shows the wrong count

If an include raises `TemplateNotFound`, move a page and its badge together. [Check where Jinja looks for the badge](https://lbliii.github.io/kida/docs/tutorials/refactor-safe-templates/#why-jinja2-cannot-find-a-template-in-the-same-folder). If the badge renders but always says zero, [trace the assignment out of the loop](https://lbliii.github.io/kida/docs/syntax/control-flow/#why-a-jinja2-loop-counter-resets). Keep the two expected outputs as tests when [moving from Jinja to Kida](https://lbliii.github.io/kida/docs/tutorials/migrate-from-jinja2/).

If the values are right but the spacing is wrong, [toggle the Jinja whitespace settings](/jinja-whitespace-visualizer/). Check the branch where the optional line disappears.

## The screenshot matches but a link test fails

Inspect the link’s accessible name. A shared header can change that name on two pages without moving a pixel. [Review the same edit on both routes with Plume](https://lbliii.github.io/plume/docs/review/#why-a-screenshot-misses-an-accessible-name-change). Check both destinations before accepting the draft.

If Playwright finds both the header and footer links, [compare their names](/accessible-name-comparison/#duplicate-links) and [scope the assertion to the banner](https://lbliii.github.io/plume/docs/review/#fix-a-playwright-strict-mode-violation-when-two-links-match).

## A direct visit loses the search form

Open the results URL in a fresh tab. Compare that response to a request carrying `HX-Request`. If only the public server returns the same fragment twice, [check the cache and the two response headers](https://lbliii.github.io/chirp/docs/get-started/search/#why-the-search-form-disappears-behind-a-cache). Keep both requests when [porting a Flask view to Chirp](https://lbliii.github.io/chirp/docs/tutorials/coming-from-flask/).

## Back brings back the results without the search form

Check whether Back made a network request. If it did, look for the form
in the response body. [Compare a visit, a list update and a history restore](https://lbliii.github.io/chirp/docs/build-apps/html-fragments/fragments/#why-does-the-htmx-back-button-show-only-results)
to find out when the page lost its surrounding HTML. If the origin sends
the right page, [try the same two requests in the cache debugger](/htmx-cache-debugger/#history-restore).

## A FastAPI redirect changes HTTPS to HTTP

Open the path with and without the final slash. If only one request changes
the scheme, inspect its first `Location` header.
[Trace the redirect through a TLS proxy](https://lbliii.github.io/pounce/docs/deployment/production/#why-does-fastapi-redirect-https-to-http)
and compare the public URL with the one the application received.

## A validation error arrives but the field stays blank

[Replay a 422 swap](/htmx-response-simulator/). Check the version of htmx first. Then see if the target remains on the page after the first correction.

## Requests stall during a rollout

If the database runs out of connections while old and new workers overlap, [calculate the peak pool size](https://lbliii.github.io/pounce/docs/deployment/workers/#how-many-database-connections-can-the-workers-open) before adding workers. When [trying Pounce alongside Uvicorn](https://lbliii.github.io/pounce/docs/tutorials/migrate-from-uvicorn/), start with the same read-only route on both ports.

## A request never reaches the HTTP/3 server

[Drop the first handshake reply](/http3-request-visualizer/#lost-handshake).
The client can send a datagram and still be waiting to send its HTTP request.

If the server already produced the response, [follow the reply through the Zoomies queue](https://lbliii.github.io/zoomies/docs/tutorials/client-server/#why-the-http3-client-gets-no-response). A diagnostic read can take the very packets you meant to deliver.

If no handshake completes, [test the asyncio return path](https://lbliii.github.io/zoomies/docs/tutorials/client-server/#diagnose-an-http3-handshake-timeout-with-asyncio). If all lines arrive together, [compare the proxy and client buffers](/asgi-streaming-debugger/).

## It only fails after packaging for macOS

Look for the missing file in the PyInstaller plan. If it’s present, check which directory the app reads from when launched in Finder. [Compare two Perch build plans](https://lbliii.github.io/chirp/docs/quality/deployment/desktop/#why-pyinstaller-cannot-find-a-data-file) before rebuilding the app.

When the file is present, [compare the paths used at launch](/pyinstaller-resource-paths/). Change the working directory and keep the bundle layout fixed.

For missing content in the generated page itself, [check the documentation build](/python-docs-troubleshooting/).

[Try the Python tools and examples](/python-developer-tools/) or [inspect the benchmark data](/python-benchmarks/).
