"""Pairs of observed results for the fixed inputs in labs/examples.

The browser workbench accepts edits separately. Keep these pairs in sync with
the assertions in the downloadable scripts when changing a dependency.
"""
from dataclasses import dataclass


@dataclass(frozen=True)
class Comparison:
    question: str
    setup: str
    first: str
    second: str
    baseline: str
    left_a: str
    right_a: str
    left_b: str
    right_b: str
    takeaway: str
    guide: str


CASES = {
    "chirp": Comparison(
        "Where did the search form go?",
        "Search for “ap”. Both requests carry HX-Request. Only the second also asks to restore history.",
        "Filter the fruit", "Go Back",
        "Check HX-Request alone",
        "apple, apricot", "apple, apricot",
        "apple, apricot", "Search form + apple, apricot",
        "Chirp Page chooses the full template for the restore. A manual branch needs to check the restore header too. This tests the route before any proxy cache.",
        "chirp/docs/build-apps/html-fragments/fragments/#can-one-route-handle-both-filtering-and-back"),
    "kida": Comparison(
        "Which field did the designer rename?",
        "The same page shows a reader and their books. Change the field on the reader and compare what each analysis can tell you before rendering.",
        "user.name", "user.display_name",
        "Jinja · undeclared names",
        "books, user", "books, user.name",
        "books, user", "books, user.display_name",
        "Both engines find the root names. Kida’s depends_on() also exposes this dotted path. You can check for a retired field without building a sample user. Computed keys still need a render test.",
        "kida/docs/advanced/analysis/#did-a-field-rename-break-the-template"),
    "pounce": Comparison(
        "Can a third replica fit into 80 database slots?",
        "Keep three workers per replica and ten slots per pool. Compare isolated pools with one thread-safe pool shared by Pounce threads in each replica.",
        "Two live replicas", "Start a third",
        "One pool per worker",
        "6 pools × 10 = 60 slots", "2 pools × 10 = 20 slots",
        "9 pools × 10 = 90 slots · 10 over", "3 pools × 10 = 30 slots · 50 spare",
        "These are calculated limits. The download checks the arithmetic and starts one local worker. Threads on free-threaded Python can share a suitable pool if your app creates it once. Pounce does not share it automatically. Check wait times and driver support. Smaller independent pools can fit too.",
        "pounce/docs/deployment/workers/#can-three-workers-fit-without-raising-the-database-limit"),
    "plume": Comparison(
        "Which one-line edit can you approve for /field alone?",
        "The journal has a home page and one entry. Approve the edited file, but allow only the entry to change. Try each draft.",
        "Edit the entry", "Edit the shared header",
        "Files in the diff",
        "field/page.plume", "/field · copy staged",
        "_components/masthead.plume", "/ and /field · blocked by unapproved /",
        "Plume renders both versions and checks the changed pages before writing the copy. Once you know which pages to open, check what their links announce in the name comparison above.",
        "plume/docs/review/#which-pages-need-review"),
    "milo-cli": Comparison(
        "Did the new CLI flag reach the tool?",
        "Start with greet(name: str). Add loud: bool = False to the registered command. Compare yesterday’s saved input fields with fresh tool discovery.",
        "Original command", "Add --loud",
        "Saved tool schema",
        "name · required", "name · required",
        "name · required", "name · required, loud · optional",
        "Milo builds the tool schema from the command signature. The host needs to refresh its tool list. Keep a separate adapter if the tool needs fewer options than the CLI.",
        "milo-cli/docs/build-clis/mcp/#did-the-new-flag-reach-the-tool"),
    "patitas": Comparison(
        "Does Install belong in the menu?",
        "Keep the text # Install between Handbook and Run. Wrap just that line in a shell code fence.",
        "Leave it in the chapter", "Put it inside code",
        "Scan lines starting with #",
        "Handbook · Install · Run", "Handbook · Install · Run",
        "Handbook · Install · Run", "Handbook · Run",
        "Patitas supplies typed Heading nodes. The comment belongs to a code block, so the menu needs no fence tracking of its own. Other Markdown parsers can recognize fenced code too.",
        "patitas/use-cases/outline/#is-install-a-heading-or-a-shell-comment"),
    "rosettes": Comparison(
        "Can the old stylesheet stay?",
        "Keep the theme selector .highlight .kd and the same Python function. Switch the class style emitted by Rosettes for the word def.",
        "Semantic classes", "Pygments classes",
        "Existing CSS selector",
        ".highlight .kd", ".rosettes .syntax-declaration · no match",
        ".highlight .kd", ".highlight .kd · matches",
        "The Pygments setting lets this rule travel with you. Check other tokens and languages before migrating a whole theme. The download writes both fragments for inspection.",
        "rosettes/docs/styling/css-classes/#can-i-keep-my-pygments-stylesheet"),
    "furatena": Comparison(
        "Can a working link still have the wrong title?",
        "Rename the Install chapter without moving install.md. Compare an unchanged list with the chapter index from a fresh build.",
        "First build", "Rename to Quick start",
        "Saved chapter list",
        "Install → /install.md", "Install → /install.md",
        "Install → /install.md", "Quick start → /install.md",
        "The destination works both times. Furatena rebuilds the label from your manual. The download checks both exported files. Publish the rebuilt indexes with the chapter.",
        "https://furatena.dev/docs/operations/deploy/#does-a-renamed-chapter-update-llmstxt"),
    "zoomies": Comparison(
        "Has the client received the reply yet?",
        "The server has handled GET /hello. Pause the in-memory exchange with the reply in your hands, then deliver those exact bytes.",
        "Hold the reply", "Deliver the reply",
        "Server log",
        "GET /hello handled", "Client has no status yet",
        "GET /hello handled", "Client received HTTP/3 200",
        "The server log looks the same in both cases. Zoomies lets your test choose when the client receives the datagrams. The download uses a temporary OpenSSL certificate. Keep a network test for actual UDP delivery.",
        "zoomies/docs/tutorials/client-server/#test-a-slow-reply-without-sleeping"),
}
