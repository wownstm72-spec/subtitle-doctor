# Proposed work

These are proposals. Please include a synthetic example when suggesting changes.

| Problem | Proposed change | Acceptance check |
| --- | --- | --- |
| Editors need to find a broken block in a long file | Include source line numbers in diagnostics | Match the same line number for LF and CRLF fixtures |
| Very short cuts can be unreadable | Add an optional minimum duration for trimming | Refuse the entire write when a proposed cut falls below the chosen duration |
| CI reports expose local directory names | Offer basename-only JSON output | Omit parent paths from both successful records and error messages |
