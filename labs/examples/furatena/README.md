# Does the chapter list follow a rename?

[Open the llms.txt checker and switch between the two builds](https://lbliii.github.io/lbliii/llms-txt-checker/#compare).
Choose **Rename to Quick start**. Both links still reach `/install.md`.
Only the rebuilt index shows the name a reader will now look for.

## Run the export yourself

In the checker, choose **Run the comparison** and download the example.
Unzip it and run this command inside the folder with `docs.yaml`, `install.md`
and `run.py`.

```sh
uv run --python 3.14t --script run.py
```

The script creates two temporary copies of a one-page manual. Each build
checks that the root index leads to the Handbook and that the chapter
file exists. Look for these lines in the output.

```text
Saved list: [Install](/install.md)  | Generated: [Install](/install.md)
Saved list: [Install](/install.md)  | Generated: [Quick start](/install.md)
```

The link label comes from the manual. To check the files after publishing,
[follow both indexes in the deployment guide](https://furatena.dev/docs/operations/deploy/#does-a-renamed-chapter-update-llmstxt).
