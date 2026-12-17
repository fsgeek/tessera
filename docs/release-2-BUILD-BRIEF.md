# Release 2: build brief for the steward (2026-12-11)

Release 2 is signed at the author's Christmas–New Year sitting (target 12-27..31, flexible). It is the first
dual-signed release under Amendment 14 (**signed by the author 2026-12-15, final text r5**, commit `cb24fdb`, `docs/phase-0-prereg-amendment-14.md`). Decision and reasoning: `docs/decisions/2026-12-05-hash-based-authorship-key.md`.

## What to build, in order

1. **`release_tool.py acquire`: dual-signature acceptance** (A14 R3 + R3a). Both signatures must pass over the same
   exact archive bytes before anything is unpacked or executed. R3 stays as it is: rule O, the single primary key,
   pinned GnuPG 2.4.4 `gpgv`. R3a: `<archive>.slhdsa.sig`, exactly 29,792 bytes, SLH-DSA-SHA2-256s, pure mode,
   empty context, verified under the out-of-band fingerprint (SHA-256 of the DER SPKI, lowercase hex). Any missing,
   extra, malformed or invalid signature gives `RELEASE_SIG`. A candidate claiming to be release 1 is refused on this
   path. There is no fallback to one signature.
2. **Tests by another model family** (Gemini via `agy --model gemini-4-neon-high`, or grok), from A14 §A14.3 and
   this brief, not from the steward's code. Run it sandboxed with `--sandbox --dangerously-skip-permissions` so it
   can run its own tests; afterwards check `git status` for any file outside its own. Cases: both valid; each
   signature missing, extra, malformed, invalid, or by another key; signatures over different archives; a
   29,793-byte or truncated SLH-DSA file; a candidate claiming release 1; a substituted tool inside an archive signed
   by only one key; disagreeing bootstrap fingerprints; (r4) a P-256 signature `gpgv` accepts but rule O rejects; the
   download path replaced after the checks. Codex reviews the code and tests. **Status 2026-12-14:** Codex acquire r1
   "ready after fixes" (`docs/reviews/release-2/`). Fixed: the `gpgv` and `openssl` qualification, inner subpacket
   truncation, and new tests (the other SLH-DSA variant, a provider-less or always-yes openssl, a swap during the last
   check). "Disagreeing bootstrap fingerprints" is a first-acceptance case (item 3), not an `acquire` case: `acquire`
   sees one fingerprint.
3. **The published first-acceptance procedure** (A14 R5a, last bullet). **Status 2026-12-14: done.** `service/verifier/release/first-accept.sh` and `docs/release-2-FIRST-ACCEPTANCE.md`; Gemini's 87 black-box tests (`tests/test_first_accept.py`); Codex r1-r3, r3 "publish as is" (`docs/reviews/release-2/`). Independent tools only (`gpg
   --list-packets`, `gpgv` with a single-key keyring, OpenSSL ≥ 3.5 `pkeyutl -verify`), with fingerprints checked
   **before** any archive code runs. It goes in release 2's relying-party guide and on the service page. Release 1's
   guide is stale; release 2 fixes it.
4. **Release-2 pins:** Bitcoin header pins for receipts since 2026-11-25, including the Apacheta ones; test rows i, i′
   and f (deferred from the 12-02 relying-party test).
5. **Sheets for the sitting** **Status 2026-12-17: dry-run sheet filled and printable** (`docs/ceremony/release-v1-2-NOTES.md` §14)., following `docs/ceremony/PROTOCOL-ISSUES.md`: the value to confirm printed at each
   step; [PHOTO] for every hex value; Part 2 short enough to type; the sheet kept outside the release tree (a
   checkout rewinds it). Include: checking the live-boot image's OpenSSL (≥ 3.5, SLH-DSA present); generating the
   SLH-DSA key; encrypted copies and a **restore test from each copy** (reproduce the fingerprint, verify a test
   signature); the re-anchoring statement (exact signed bytes, cutoff, full commit ids, release 1's archive digest,
   the receipt inventory or its hash, which witnesses were checked); signing release 2 with both keys; OTS.
6. **A keyless dry run** for the author (~12-19..24): the sheets walked through without production keys. The
   rehearsals of 11-26 and 11-28 showed that a human reading the sheet finds what model reviews miss.

## Before publication

- The SLH-DSA fingerprint published in **ORCID and Zenodo** (A14's two qualifying channels; both meet the control
  test: custody record, 2026-12-07). The DNS TXT record may carry it but doesn't count.
- The custody record updated: the SLH-DSA key, its encrypted copies and the accepted signing-host exposure (A14 rule 5).

## Traps already met

- Never `uv run` in `service/*` (dependency confusion, 2026-12-09). Use `.venv/bin/python`.
- The Tails image may lack OpenSSL 3.5. Check at the dry run, not at the sitting.

## Added 2026-12-12: the name `tessera-verify` is taken on PyPI

An unrelated package of that name exists on PyPI (first release 2026-11-12; see
`docs/incidents/2026-12-09-dependency-confusion.md`). Release 2 must make the collision harmless: the relying-party
guide and the service page say **never install the verifier from PyPI or any index; acquire it only from the signed
release**; and consider renaming our distribution (e.g. `tessera-v1-verifier`) so a search or a copied `pip` line
can't resolve to the stranger's package. Every `pyproject.toml` that depends on our verifier keeps its
`[tool.uv.sources]` path pin.

## Open decision (author), due before the sheets are printed (~12-18): pre-commit any next keys at the sitting?

Discussed 2026-12-12 (forward chain, V2 core C-8). Options: **neither**; **next SLH-DSA release key only** (steward's
lean: software key on separate encrypted media, digest published in the anchored record; no new hardware; practises
C-8 for January; the leg V2 keeps); or **next P-256 release key and/or next root key too** (new token and separate
custody; commits V1's shape, which the V2 plan retires). Independent of signing the successor window's key assertion
with the current root key (owed to Yanantin by 12-20). If chosen, it adds two or three steps to the sheet and to the
dry run, and a later amendment makes the digest binding.
