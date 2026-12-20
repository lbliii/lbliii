# Reproduce the Python benchmarks

Use macOS or Linux with uv and free-threaded Python 3.14. From this directory run

~~~sh
PYTHON_GIL=0 uv run --python 3.14t run.py
~~~

The suite writes results.json in your current working directory. Keep a copy of an earlier run before repeating it. It starts short-lived loopback servers, verifies worker identities, records process-tree RSS, then compares fixed-size batches with the GIL off and on. The memory fixture has no database. The CPU workloads contain no network requests.

Read the [charts, sample ranges and caveats](https://lbliii.github.io/lbliii/python-benchmarks/). Compare your results using the same build and package versions. The reports compare results.json with a second run saved as repeat.json. Review their findings and machine description before updating the data.
