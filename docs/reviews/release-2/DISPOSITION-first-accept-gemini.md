# Gemini's black-box tests of first-accept.sh (2026-12-14)

Gemini (`agy --model gemini-4-neon-high`, brief `GEMINI-first-accept-brief.txt`) wrote
`service/verifier/tests/test_first_accept.py`: 48 tests from `docs/release-2-FIRST-ACCEPTANCE.md` and A14.2/A14.3. It
was told not to read the script, which the steward cannot verify; independence is therefore as claimed. Its
predictions are committed in the file's docstring.

First run: 46 passed, 2 failed.
- **A dual-signed archive claiming release 1 was ACCEPTED** (predicted fail). A real defect: A14.1(c) and A14.3
  require refusal, and the procedure never read `RELEASE.json`. **Fixed** with step 7a: the release number must not
  be 1, `release_key_successor` must be null, and the namespace must be PRODUCTION, all read from the private copy
  before ACCEPTED.
- **An existing `--out` directory** printed ACCEPTED, then exited 2 with mkdir's message first on stderr. Gemini
  expected exit 1 and flagged the text as ambiguous. **Fixed:** an existing `--out` is a usage error, checked before
  anything else (exit 2, `ERROR:`), and mkdir's message is suppressed. The test's one assertion was changed to the
  clarified text, marked `STEWARD EDIT` in the file.

Gemini also reported ambiguities in the text, now resolved in it: a missing file in step 3 is `RELEASE_SIG`; the
SLH-DSA fingerprint is case-insensitive; a malformed fingerprint is exit 2, not a disagreement.

After the fixes: 48/48, and 144/144 across the three release suites.

## After Codex first-accept r1 (2026-12-14)

The script was rewritten (every predicate on the raw bytes; three named fingerprint sources). Gemini (brief
`GEMINI-first-accept-brief-r2.txt`) updated its suite to the new command line. It added black-box tests for every
concrete input in `CODEX-first-accept-r1.md`, using its own pure-Python OpenPGP signer so the crafted signatures
are valid: non-shortest subpacket length, duplicate creation time, unknown critical subpackets, a leading trust
packet, a wrong hash prefix, `88 00`, trailing archive bytes, a NUL in a header, `A//B` and `A/`, file versus
directory, nested manifest decoys, release `01`, two-against-one channel disagreement, a dangling `--out` symlink, and
a fake `gpgv` 2.4.4 that fails the built-in vectors. **87 passed, and every pre-run prediction matched.**
