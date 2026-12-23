**HIGH — PARTIAL** — `docs/ceremony/tails-probe.sh:7–10,35–50`. Target validation, USB ancestry and fresh filenames are fixed. With stable mounts, no other volume is targeted. Mount replacement after validation can still redirect writes or remounts. The temporary script also writes to `$TMPDIR` before validation.

**MEDIUM — ANSWERED** — `docs/ceremony/tails-probe.sh:35,40,42–45`. Failed observations now prevent success.

**LOW — ANSWERED** — `docs/ceremony/sign-release.sh:70–79`, `service/verifier/tests/test_sign_release_platform.py:53–54`. Empty-first duplicates are rejected. No other signing-script behaviour changed.

**sign-release.sh with both sheets — publish as is**

**tails-probe.sh — publish after fixes**