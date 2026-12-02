# V1 dead-service test: pre-registration (steward, 2026-12-02)

Registered before the run. Definition (`docs/decisions/2026-10-27-v1-signer-placement.md` item 4): "A clean VM outside
AWS verifies receipts with the Tessera endpoint switched off." Met here without interrupting production, and more
strictly: the VM (Azure `pippin`, Ubuntu 24.04, created 2026-12-01 by the author, shares nothing with Tessera's
operations) downloads the public release and the receipts, then **all outbound traffic is dropped** except the
steward's established SSH session, and verification runs with no Tessera and no network.

The run follows the service page draft (wamason.com branch `tessera-service-page`) step by step as written; any step
that does not work as written is a finding against the page.

| Receipt | Why | Expected |
|---|---|---|
| `2252a577…` (issued 2026-11-23) | covered by release 1's pins | `VALID_STRICT / OK` |
| the same with one byte changed | tamper | `INVALID` |
| `735f58e2…` (issued 2026-12-02) | anchors not pinned by release 1 | `UNVERIFIABLE / HEADERS_NOT_COVERED` |

Pass: all three as expected, from the published release alone, offline.

## Result, 2026-12-02 (run by the steward over SSH, following the service page draft `01c97ac` step by step)

**PASS.** All three as registered, with all outbound traffic dropped (GitHub, the Tessera API and blockstream.info
confirmed unreachable before verifying):

| Receipt | Expected | Got |
|---|---|---|
| covered `2252a577…` | `VALID_STRICT / OK` | `VALID_STRICT / OK`, T 2026-11-23T14:23:10Z |
| tampered (one bit in `a_sig`), `12bfc7ce…` | `INVALID` | `INVALID / TAG_UNKNOWN` |
| uncovered `735f58e2…` | `UNVERIFIABLE / HEADERS_NOT_COVERED` | `UNVERIFIABLE / HEADERS_NOT_COVERED` |

Page steps as run: (1) fingerprint from Zenodo and from `_tessera-release-key.willay.org` (DNSSEC `ad`), both
`CADC…035E`; (2) the three files from the GitHub release, hashes equal to the approved ones; (3) one-key check
`1 CADC96CF…035E`, then `gpgv`: Good signature; (4) the page's nine lines extracted `release_tool.py` from the verified
archive, `5225491c…`; (5) `acquire … --out DIR`: `ACQUIRED PRODUCTION release 1 … unpacked into DIR and installed`
(uv fetched CPython 3.14.10; cryptography 50.0.2 from the lock); (6) the page's `tessera-verify` command and paths,
as written.

**Findings against the page (to fix before it goes live):** a fresh Ubuntu 24.04 has no `dig` (needed for the DNS
channel: `bind9-dnsutils`), and none of step 5's prerequisites: the page names `uv`, `cc` and `make` but should say
how to get them (`sudo apt install build-essential`; `uv` from its official installer).

**What this run does and does not show** (correction 2026-12-02, after review): the operator was the steward, who
knows the system; this is not a stranger's run. Two prerequisite gaps were found and added to the page afterwards.
Stated plainly: after setup, the verifier produced all three expected results with network access cut. The tamper
(one bit in `a_sig`) was rejected by the parser (`TAG_UNKNOWN`) before any signature check, so it exercises parsing,
not signature verification; case b of the relying-party test (attacker keys) covers the cryptographic path.
