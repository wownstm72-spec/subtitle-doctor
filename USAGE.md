# Operator guide

## Choose a mode

| Task | Command after python subtitle_doctor.py | Successful result |
| --- | --- | --- |
| Check structure | `a.srt b.srt` | Both files pass |
| Plan sorting and numbering | `a.srt --preview` | Changes listed, no writes |
| Plan timing cuts | `a.srt --preview --trim-overlaps` | Earlier ends capped at the next start |
| Save a copy | `a.srt --fix new.srt` | New file with canonical timestamps |
| Save with cuts | `a.srt --fix new.srt --trim-overlaps` | New file after timing review |

Use quotes around paths containing spaces. Use `./-name.srt` for names beginning with a dash. Supply one input per write. Preview and check support multiple files.

## Interpreting results

A cue reference identifies the original one-based block position. A long cue covering two later cues produces two warnings. When several preceding cues overlap a block, the report identifies one with the latest end. Touching boundaries are valid.

Add `--json` for an array in input order. Each record has path, status, issues and errors. After parsing, cues counts valid blocks. Successful plans add bytes_changed and changes. Each change includes block, old_number, new_number, old_end_ms and new_end_ms. Formatting alone can change bytes with an empty changes array. A successful write adds written.

* 0 means the requested operation succeeded. A successful preview can still list issues in the original.
* 1 means structural findings in check mode or unresolved overlaps in a repair plan.
* 2 means invalid input, ambiguous equal starts during trimming, an I/O failure or invalid arguments. Argument errors produce CLI help on stderr.

The process returns the highest file status. Check the status before using output. An interrupted write or full disk can leave an incomplete new file.

## Format and privacy

Use regular UTF-8 files up to 8 MiB with an optional BOM. Separate numbered blocks with blank lines. Each needs a number of 1–12 ASCII digits, a timing line such as `00:00:01,000 --> 00:00:03,000`, and nonblank text. Hours take 2–8 digits. A period may replace the comma. CRLF, CR and LF are accepted.

Output uses LF, UTF-8 without BOM, comma milliseconds and sequential numbers sorted by start. Text line spacing within nonblank lines is retained. The tool checks the serialized cues before opening the destination. Literal arrows (-->) in text are rejected as possible missing separators. Position metadata, WebVTT and legacy encodings are unsupported. It cannot judge synchronization with audio or reading speed.

Run in a trusted directory. Input paths may follow symlinks. Review paths before sharing reports. Treat caption markup as untrusted text when displaying it in other software. Review cuts in your player, especially for lyrics and simultaneous speakers.
