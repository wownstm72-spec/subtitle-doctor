# Security

Please report unintended file writes, disclosure of caption content or resource exhaustion privately. If the repository offers Security → Report a vulnerability, use it. Otherwise open an issue requesting a private reporting channel and omit technical details until one is available.

In private, include the version, operating system, impact and a minimal synthetic reproduction. Remove real transcripts, account identifiers, tokens and private paths.

## Local use

Run as an ordinary user in a directory you control. The CLI reads local paths, including input symlinks. It creates the destination exclusively. The 8 MiB input limit applies per file and does not bound total memory use. An interrupted write can leave a partial copy.

Reports include paths. Treat paths, subtitle markup and output files as untrusted data. Escape them before rendering in HTML. Check the exit code and review timing cuts before publishing.
