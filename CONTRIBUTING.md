# Contributing

Reproduce the problem with invented text. Replace any private paths in the report and include the Python version, exact command, expected result and actual exit status. For security issues, follow [SECURITY.md](SECURITY.md).

## Make a change

1. Create a branch in your fork. Run the suite from the project root with Python 3.9 or later.
2. Add a small failing example under tests. For timing changes, assert exact millisecond values and verify the original file survives unchanged.
3. Implement the smallest change that passes the test. Preserve offline operation, exclusive output creation and explicit consent for timing cuts.
4. Run the following checks. Confirm the preview ends the first caption at 2500 ms and creates no file.

```sh
python -m unittest discover -s tests -v
python subtitle_doctor.py examples/demo.srt --preview --trim-overlaps --json
```

In the pull request, describe how to reproduce the issue and list tests you ran. Update USAGE.md for changes to flags, exit status or report fields. Use only synthetic fixtures you can share under MIT.
