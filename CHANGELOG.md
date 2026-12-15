# Changes

## 0.2.0 — prepared for publication

- Check multiple SRT files in one invocation and export per-file JSON results.
- Preview renumbering and exact timing cuts without writing a file.
- Detect nested conflicts and distinguish out-of-order, disjoint intervals from overlaps.
- Reject ambiguous arrows in cue text to prevent merging adjacent blocks with a missing separator. This also rejects literal arrows in dialogue.
- Preserve trailing spaces on nonblank text lines. Reparse generated output before creating the destination.
- Limit input and repaired files to 8 MiB each.

## 0.1 — supplied prototype

Single-file validation, sorting, renumbering and optional overlap trimming.
