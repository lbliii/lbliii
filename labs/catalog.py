"""Stable gallery URLs, experiment notes and destinations in the individual manuals."""
from dataclasses import dataclass

BASE = "https://lbliii.github.io/"

@dataclass(frozen=True)
class Lab:
    name: str
    slug: str
    title: str
    question: str
    task: str
    steps: tuple[str, str, str]
    finding: str
    limit: str
    guide: str
    follow: str
    study: str = ""

LABS = {
"receipt": Lab(
        "Kida", "jinja-whitespace-visualizer", "Jinja2 whitespace visualizer",
        "Why does a three-line receipt have two extra blank lines?",
        "Turn on trim_blocks and lstrip_blocks one at a time. Then switch to an unpaid receipt.",
        ("Order", "Paid when the condition holds", "End"),
        "Indentation before a tag and the newline after it are separate characters. Turn on both settings to match the Kida receipt. Trimming both sides of the opening tag can join words you wanted on separate lines.",
        "The browser uses saved outputs from Jinja2 and Kida for this template. Run the download to see both engines render every combination.",
        "kida/docs/syntax/control-flow/#why-does-jinja2-leave-extra-blank-lines", "Trace a blank line in both templates"),
    "stream": Lab(
        "Pounce", "asgi-streaming-debugger", "ASGI streaming debugger for FastAPI",
        "Why does StreamingResponse send three chunks at once?",
        "Set the threshold to zero, then make the client wait for the entire body. Watch the first visible byte move.",
        ("Three 100-byte chunks", "400-byte proxy threshold", "First output after 2 seconds"),
        "The response ends before the simulated proxy fills its buffer. A client that reads the whole body produces the same delay even if the proxy forwards every chunk.",
        "This timing model has no network latency, compression or flush timer. It never contacts your server. The Python example times three short lines directly from FastAPI on Pounce.",
        "pounce/use-cases/streaming/#deploy-the-fastapi-stream-on-free-threaded-python", "Deploy the stream and compare routes"),
    "swap": Lab(
        "Chirp", "htmx-response-simulator", "htmx response and swap simulator",
        "Why is the 422 message visible in the Network panel but missing from the form?",
        "Keep the response fixed and change the policy to Chirp managed htmx 4. Then try replacing the target itself.",
        ("Title loses focus", "422 with a length hint", "An empty error region"),
        "The htmx 2 default skips the error response. Chirp’s managed htmx 4 policy allows this 422. An inner swap preserves the target for the next edit.",
        "A model of one local HTML swap with a plain text message. Custom response rules, headers and out-of-band updates are outside this example. The Python download checks both server responses.",
        "chirp/docs/build-apps/forms-data/forms-validation/#why-does-htmx-receive-a-422-but-show-no-validation-error", "Build the live title check"),
    "compat": Lab(
        "Patitas", "markdown-compatibility-checker", "Markdown compatibility checker",
        "Will a code block stay inside a numbered list when you change Markdown parsers?",
        "Delete the three leading spaces on each line of the fenced block. Then remove the table and compare again.",
        ("A two-step guide", "Indented code in step one", "A table below the list"),
        "Both parsers place the indented code inside the first step. The table shows where the dialects part ways. A CommonMark paragraph becomes a table in GFM mode.",
        "This compares simplified block outlines from markdown-it and Marked. It omits inline formatting, raw HTML details and host-specific extensions. The download repeats the list check with Patitas and markdown-it-py.",
        "patitas/docs/syntax/code/#why-does-a-markdown-code-block-break-my-numbered-list", "Keep highlighted code inside a step"),
    "schema": Lab(
        "Milo", "mcp-schema-validator", "MCP tool input schema validator",
        "Will a host recognize the required name and optional flag in your MCP inputSchema?",
        "Paste the inputSchema or a tool definition. Change the root type to array to see the object requirement.",
        ("greet --name Ada", "name is required", "loud defaults to false"),
        "A boolean switch needs a boolean value in the tool call. The string “true” can look identical in a form, yet it fails the argument check in the Python example.",
        "Checks the object root and JSON Schema 2020-12 meta-schema. This does not fetch references, test arguments, or validate the full protocol. Run the download to check values against Milo’s emitted schema.",
        "milo-cli/docs/build-clis/mcp/#check-the-command-before-connecting-a-host", "Test the CLI and the MCP call"),
    "paths": Lab(
        "Perch", "pyinstaller-resource-paths", "PyInstaller resource path debugger",
        "Why can a Python app read sample.csv in a terminal but lose it when launched from Finder?",
        "Choose Module directory. Next change the destination to data and try reading data/sample.csv.",
        ("sample.csv at the data root", "Finder starts elsewhere", "The relative lookup misses"),
        "The working directory can change between launches. Locate the read-only resource beside the bundled module and include any destination subdirectory in the lookup.",
        "This compares paths for a top-level module in an example macOS app. It never opens files on your computer. The download creates a temporary layout and runs a Python module from another directory.",
        "chirp/docs/quality/deployment/desktop/#why-is-my-pyinstaller-window-blank-when-the-source-app-works", "Check a packaged Chirp route"),
    "pounce": Lab(
        "Pounce", "asgi-worker-calculator", "ASGI worker and database pool calculator",
        "Can a rolling deploy exhaust your database even when steady traffic fits?",
        "Try three workers per replica. Then change the extra replica count to zero and compare the peak.",
        ("2 live + 1 starting", "3 pools × 10 slots each", "90 slots for a budget of 80"),
        "One extra replica takes this app from 60 to 90 possible connections. With an 80-slot budget, two independent pools per replica fit at peak. A pool can open fewer connections than its limit.",
        "Use independent pools for processes that each create one engine. Select shared only when the workers really use one pool per replica. The result is a connection ceiling. Measure latency and memory before choosing a worker count. The local example also starts one loopback worker.",
        "pounce/docs/deployment/workers/#how-many-database-connections-can-the-workers-open",
        "Choose a worker model", "uvicorn-pounce-memory"),
    "chirp": Lab(
        "Chirp", "htmx-cache-debugger", "htmx cache and Vary header debugger",
        "Why does opening a search URL sometimes show a list without its form?",
        "Paste the response headers from a GET that serves a fragment. Try adding Vary: HX-Request.",
        ("GET /search?q=ap", "HX-Request: true", "List fragment"),
        "The same URL serves a complete page to a normal visit. When a cache stores both variants under one key, the next reader can get a fragment. The example sends both requests and checks which response contains the form.",
        "This models two GETs at one URL. Check the proxy’s actual cache key, storage policy and response headers on both variants. Remove cookies and credentials before pasting.",
        "chirp/docs/get-started/search/#why-the-search-form-disappears-behind-a-cache", "Run the fruit search"),
    "kida": Lab(
        "Kida", "jinja-template-variables", "Jinja template variable inspector",
        "Which names must a caller supply when a template loops over records?",
        "Change user.name to author.name. The loop variable stays local while the caller’s input changes.",
        ("books from caller", "book inside loop", "book.title on each row"),
        "Pass books and user. Supplying a separate book would hide the distinction between an input and an iteration variable. The download asks Kida for the required context and renders a real row.",
        "This browser preview parses a Jinja subset with Nunjucks. It tracks simple loops, assignments, conditionals and filters. Use the Python example for Kida syntax, includes and application globals.",
        "kida/docs/tutorials/refactor-safe-templates/#why-jinja2-cannot-find-a-template-in-the-same-folder", "Check a template refactor", "jinja-kida-rendering"),
    "patitas": Lab(
        "Patitas", "markdown-ast-explorer", "Markdown AST explorer",
        "Why does a shell comment appear in a generated table of contents?",
        "Move the hash line outside the code fence. Compare the tree and heading list.",
        ("Markdown source", "Fenced code block", "Two real headings"),
        "A hash inside the example belongs to the code block. The browser shows a CommonMark tree from markdown-it. The Python example prints Patitas nodes for the same input.",
        "The browser groups block tokens and their inline children. Patitas node names, extensions and source spans can differ. Raw HTML is never rendered here.",
        "patitas/use-cases/outline/#extract-a-markdown-section-between-headings", "Extract one section", "python-free-threading"),
    "rosettes": Lab(
        "Rosettes", "syntax-highlighting-playground", "Syntax highlighting playground",
        "Does your stylesheet match the classes emitted by the highlighter?",
        "Switch between the default and Pygments class names. Copy the HTML and CSS into a scratch page to see how the wrapper and selectors fit together.",
        ("Original source", "Lexer token classes", "Stylesheet selectors"),
        "The sample programs all compute a total. Keep the language fixed and change only the class style to isolate a selector mismatch. The Python example writes a fragment for each language.",
        "The browser uses real fragments generated by Rosettes for these three snippets. It does not run a Python lexer on arbitrary input. Change the downloaded source for your own code.",
        "rosettes/docs/styling/css-classes/#why-python-markdown-code-blocks-have-no-colors", "Diagnose missing colors", "pygments-rosettes-highlighting"),
    "bengal": Lab(
        "Bengal", "yaml-frontmatter-validator", "YAML frontmatter validator",
        "Why is a page still marked as a draft when the file says false?",
        "Remove the quotes around false. Watch the type change without changing the letters.",
        ("Quoted false", "String value", "Check the draft flag"),
        "A quoted value is text. Write draft: false for a boolean and use a list for separate tags. The example reads a Markdown file, checks the flag and passes the fields to Bengal.",
        "This checks YAML 1.2 syntax and a small authoring profile for title, tags and draft. Other keys pass through. Your site can impose additional rules or use another YAML schema.",
        "bengal/docs/tutorials/migration/from-mkdocs/#keep-an-old-mkdocs-url-working", "Verify the published URL"),
    "plume": Lab(
        "Plume", "accessible-name-comparison", "Compare accessible names in HTML",
        "Can the label of a button change while both screenshots look identical?",
        "Edit the aria-label in the second example. Then remove it and see which words supply the name.",
        ("Read on screen", "aria-label on button", "Read journal announced"),
        "The visible word stays Read while the longer name changes. A test that locates the old button by role and name can now fail. The Python example renders both Plume versions and prints their aria-label values.",
        "Compare one button or link and its text or local label references. The preview uses dom-accessibility-api on an isolated subset of markup. Styles, scripts, images, external labels and the wider page are excluded. Confirm on the rendered page with assistive technology.",
        "plume/docs/review/#why-a-screenshot-misses-an-accessible-name-change", "Review the full journal"),
    "milo-cli": Lab(
        "Milo", "cli-to-mcp-schema", "CLI to MCP tool schema preview",
        "Which command arguments will a tool caller need to send?",
        "Change the name or type of a parameter. Give it a default and check the required list.",
        ("name: str", "No default", "Required JSON field"),
        "In the greeting example, name is required and loud defaults to false. Run the download to compare with the schema Milo reports through list_tools, including documentation from the function.",
        "Use a single Python signature with simple typed parameters and JSON-style scalar defaults or True and False. The preview does not execute Python or inspect decorators. Milo’s generated schema is authoritative.",
        "milo-cli/docs/get-started/migrate-existing-cli/from-typer/#check-both-command-lines", "Test the command line"),
    "furatena": Lab(
        "Furatena", "llms-txt-checker", "llms.txt structure and link checker",
        "Can a reader follow your documentation index from the project name to a page?",
        "Paste an llms.txt file and set its public URL. Look at where relative links lead and try duplicating one.",
        ("llms.txt", "llms/manual.txt", "install.md"),
        "Furatena’s root file can point to a second index. The download builds a one-page manual locally and checks both files before printing the path to Install.",
        "This checks the title, summary, sections and inline Markdown links. It resolves their destinations locally without fetching them. It cannot determine reachability, indexing or how an agent will rank a result.",
        "https://furatena.dev/docs/operations/deploy/#machine-readable-endpoints", "Check deployment endpoints"),
    "zoomies": Lab(
        "Zoomies", "http3-request-visualizer", "HTTP/3 request visualizer",
        "How can a server handle GET /hello while its client still has no status?",
        "Step through a recorded in-memory exchange. Pause at the request before delivering the response.",
        ("Client sends GET", "Server queues reply", "Client receives 200"),
        "A handler can finish before the client sees any data. The example transfers the reply explicitly. Run it with OpenSSL on your path to create a temporary test identity and print the datagram sizes.",
        "This is one local Zoomies trace with no network socket. Each step represents a transfer call, which can carry several datagrams. Counts and sizes can vary. The sequence is not a timing measurement.",
        "zoomies/docs/tutorials/client-server/#why-the-http3-client-gets-no-response", "Trace the exchange"),
    "perch": Lab(
        "Perch", "pyinstaller-data-checker", "PyInstaller data file checker",
        "Will a packaged app find sample.csv beside its entry module?",
        "Paste the data arguments from your macOS build plan. Change the destination from a dot to a directory and compare the expected path.",
        ("sample.csv", "Destination .", "Bundle data root"),
        "The destination determines where to look after packaging. The example uses a pinned checkout of Perch and inspects its dry run. It checks the plan without opening a window.",
        "Enter explicit POSIX file mappings, one per line. Directory copies, globs, symlinks and Windows drive letters require separate checks. A matching plan does not verify the built app.",
        "chirp/docs/quality/deployment/desktop/#why-pyinstaller-cannot-find-a-data-file", "Check the desktop bundle"),
}
