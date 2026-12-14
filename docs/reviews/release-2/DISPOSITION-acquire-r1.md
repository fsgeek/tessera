# Disposition of Codex acquire r1 (steward, 2026-12-14)

Verdict: "ready after fixes". Every finding is accepted.

| Finding | Disposition |
|---|---|
| H1: the `gpgv` pin is not enforced | **Fixed.** `qualify_gpgv` requires `gpgv (GnuPG) 2.4.4` and upstream's exit statuses on three built-in release-format vectors (cases 01, 03 and 07 of `service/release-vectors`: valid 0, wrong key and corrupted nonzero). An always-zero `gpgv` fails on the wrong-key vector. Checked: system 2.4.8 refused, a fake refused, the upstream 2.4.4 build (`service/release-vectors/work/up`) qualified. The tests run with that build first on PATH (`tests/conftest.py`, overridable with `$TESSERA_GPGV`). Gemini's test bodies are untouched. |
| H2: no first-acceptance evidence | **Accepted as item 3, which is not built yet.** "Disagreeing bootstrap fingerprints → stop" belongs to the independent procedure, because `acquire` sees only one fingerprint. The brief now says so and cites r4. |
| M: inner subpacket truncation raises a traceback | **Fixed.** A bounds check in `subpackets`, plus `IndexError` mapped to `RELEASE_SIG`. New test. |
| M: the archive-swap test narrows the outcome and the timing | **Answered with a new test** in `test_release_tool.py`: the swap runs inside the SLH-DSA check (the last), and either registered outcome is accepted, with the checked bytes' hash if acquired. Gemini's test is kept as written. Its stronger assertion matches the interface's snapshot promise, which the code meets. |
| M: the algorithm pin and a missing provider are untested | **Fixed and extended.** New test: a valid SLH-DSA-SHAKE-256s signature (same 29,792 bytes) under its own matching key and fingerprint is refused by the pin. `qualify_openssl` (3.5 or later, a built-in SLH-DSA-SHA2-256s known-answer signature verifies, the same signature with one byte flipped is refused) closes the fail-open path Codex pointed to. An `openssl` that prints success regardless is now refused. Tests cover always-yes, no provider and version 3.4. |
| L: the interface overpromises on refusal, and RELEASE_SIG for release 1 | **Fixed in the interface:** a failing `install.sh` (after every check) leaves DIR. The release-1 code is noted as this tool's choice, which A14 leaves open. A missing SLH argument is noted as a usage error (exit 2). |
| L: test claims exceed their assertions | Noted. The new tests assert their claims directly. Gemini's suite is not edited, to keep its independence. |

Tests: `test_release_tool.py` + `test_release2_acquire.py` 94/94 (36 + 7 new + 51). The full verifier suite passes
229/229 against upstream gpgv 2.4.4 and OpenSSL 3.5.5.
