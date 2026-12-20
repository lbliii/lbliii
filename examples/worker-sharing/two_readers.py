"""Give two readers one catalog. Run with Python 3.11 or newer, no packages needed."""

import contextvars as ctx
from concurrent.futures import ThreadPoolExecutor
from threading import Event
from types import MappingProxyType

CATALOG = MappingProxyType({"install": "Install", "releases": "Releases"})
current_page = ctx.ContextVar("current_page")


def browser_title():
    slug = current_page.get()
    return CATALOG[slug]


def open_tabs(*, separate):
    ada_started = Event()
    ben_selected = Event()
    shared_page = None

    def render(reader, slug):
        nonlocal shared_page
        if reader == "Ben" and not ada_started.wait(timeout=5):
            raise TimeoutError("Ada never started")
        heading = CATALOG[slug]

        if separate:
            token = current_page.set(slug)
        else:
            shared_page = slug

        try:
            # Make the same overlap happen on every run, even on a single core.
            if reader == "Ada":
                ada_started.set()
                if not ben_selected.wait(timeout=5):
                    raise TimeoutError("Ben never chose a page")
            else:
                ben_selected.set()

            title = browser_title() if separate else CATALOG[shared_page]
            return reader, heading, title
        finally:
            if separate:
                current_page.reset(token)

    with ThreadPoolExecutor(max_workers=2) as pool:
        ada = pool.submit(render, "Ada", "install")
        ben = pool.submit(render, "Ben", "releases")
        return ada.result(), ben.result()


if __name__ == "__main__":
    for separate in (False, True):
        if separate:
            print()
        print("One selection per request" if separate else "One shared selection")
        print("     Heading   Tab")
        for reader, heading, title in open_tabs(separate=separate):
            print(f"{reader}  {heading:<10}{title}")
