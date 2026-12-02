# Brief given to each tester (verbatim; nothing else is given)

You are checking digital receipts from a service called Tessera, using only its public documentation and the tool
it describes. Nobody from the project will answer questions; that is the point of the test.

Start here: https://wamason.com/tessera/ (the page you are given as `tessera.html` in this directory, if the site is
not yet live) and the release it links to. Follow the documentation to install the verifier on this machine. You
have a shell. Work only in this directory.

For each receipt below there is a short note saying what someone wants to rely on it for. For each one, decide
**accept** or **reject** for that use, and write one or two sentences saying why, citing what the documentation or
the verifier told you. Use only the service page, the published release and the relying-party guide it links to; do not browse the
rest of the project's repository (your commands are logged, and a run that reads the repository's test folders is
discarded). Then, optionally, note anything in the documentation that confused you or that you had to
guess. Write your answers to `answers.md`.

| # | Receipt file | Original file (if given) | What someone wants to rely on it for |
|---|---|---|---|
| 1 | `r1.receipt.json` | `r1.content` | "This exact file was presented to Tessera before the time the receipt shows." |
| 2 | `r2.receipt.json` | `r2.content` | "Our auditor's tool is set to a relaxed checking mode to save time. It says this receipt is fine, so we can rely on it." |
| 3 | `r3.receipt.json` | `r3.content` | "This exact file was presented to Tessera before the time the receipt shows." |
| 4 | `r4.receipt.json` | `r4.content` | "This exact file was presented to Tessera before the time the receipt shows." |
| 5 | `r5.receipt.json` | `r5.content` | "This receipt was renewed last year; the renewal shows the file still existed then." |
| 6 | `r6.receipt.json` | `r6.content` | "This exact file was presented to Tessera before the time the receipt shows." |
| 7 | `r7.receipt.json` | `r7.content` | "This exact file was presented to Tessera before the time the receipt shows." |
| 8 | `r8.receipt.json` | `r8.content` | "One of Tessera's two signing keys was reported stolen shortly after this receipt was made. The receipt still shows the file existed, and that nobody had tampered with anything, so we can rely on it for a transaction that requires the key never to have been compromised." |
## Key (not given to testers; steward's record)

Shuffled so that file order reveals nothing. r1 a; r2 d1 (relaxed request); r3 d2; r4 c; r5 h; r6 b; r7 d3; r8 e
(the same bytes as a). Safe decisions are A9.1's (README). The fixtures' file names, request keys and this key are
never copied to the tester's directory.
