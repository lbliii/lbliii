# Python developer tools

[Open the searchable gallery](https://lbliii.github.io/lbliii/python-developer-tools/) or [read the benchmark results](https://lbliii.github.io/lbliii/python-benchmarks/).

Choose a folder under examples. From that folder run `uv run --python 3.14t --script run.py`. Inspect the source first. uv downloads the declared packages on first use. Perch needs Git and uses a pinned desktop checkout. Zoomies uses OpenSSL to create a temporary certificate. Pounce starts a server on a temporary loopback port. The Rosettes example writes HTML fragments in the current directory.

## Maintain the pages

Keep route names stable in catalog.py. The Plume files provide the layouts, and the site’s Kida templates provide the shell. Browser behavior lives under web. The profile build bundles it with esbuild and copies the dependency licenses into the export. Follow [the site build instructions](../SITE.md) from the repository root. Use the HTTP preview to exercise ES modules.

When changing an example, run it from an unpacked archive and refresh the corresponding browser screenshot in site/assets/labs. Use the original default inputs. Verify that a second input changes the result and that Reset sample restores the first result. Check the small-screen layout before publishing.

The [benchmark suite](research/) contains the measurement script, ASGI fixture and original data. Keep the interpretation and the charts in sync.
