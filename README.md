# Subtitle Doctor

Check SRT captions before export. Preview every timing cut in milliseconds, then save a separate copy. The Python CLI runs offline with the standard library alone.

## Try the multilingual subtitle example

Use Python 3.9+ from this directory. On Windows, you can substitute `py` for `python`.

```sh
python subtitle_doctor.py examples/demo.srt --preview --trim-overlaps
```

The first caption ends at 3 seconds. The next starts at 2.5 seconds. Preview shows the proposed half-second cut and both number changes.

```text
Block 1: #4 -> #1, end 3000 -> 2500 ms
Block 2: #6 -> #2, end 5000 -> 5000 ms
```

If those captions should appear together, keep the original. Otherwise, write and check the copy.

```sh
python subtitle_doctor.py examples/demo.srt --fix corrected.srt --trim-overlaps
python subtitle_doctor.py corrected.srt
```

The output path must be unused. A malformed block stops the entire repair. Equal start times require a human decision.

## Check a batch

```sh
python subtitle_doctor.py en.srt ko.srt ja.srt --json
```

A report includes paths and structural diagnostics. Caption lines stay out of the report. Use check mode in CI to fail on overlaps, numbering errors or unsorted cues.

## Development

Run `python -m unittest discover -s tests -v` from the project root. The suite includes deterministic generated timelines and regression cases for nested overlaps and missing separators. For a bug report, include the command, Python version, expected result and a short invented example. Keep private footage and transcripts out of issues.

Version 0.2.0 adds batch reports, previews, nested interval checks and round-trip verification to the original single-file checker. This is an early project developed with AI assistance.

[Usage and limitations](USAGE.md) · [MIT license](LICENSE)

[Contribute](CONTRIBUTING.md) · [Security](SECURITY.md) · [Changes](CHANGELOG.md) · [Roadmap](ROADMAP.md)
