# Disposition of Codex first-accept r1 and r2 (steward, 2026-12-14)

**r1** ("publish after fixes"): the script was rewritten so every predicate reads the raw bytes, with no `gpg`
listing parsed. Three named fingerprint sources, all required. The private `gpgv` copy is qualified on three vectors
and then used. The hash prefix is checked here and, newly, in `release_tool.verify_bytes`. The manifest has a closed
key set. The whole archive is parsed. Unpacking is guarded. Gemini's suite was updated to these and covers every r1
input (87/87).

**r2** ("publish after fixes"), all accepted:
- **MEDIUM, the manifest flattening skipped `parts`:** fixed. The manifest is read from a file, printable ASCII only,
  with its length checked. `parts` must be exactly the archive's other paths in canonical order, each mapped to that
  part's SHA-256, as `release_tool.check_bindings` requires. `source_commit`, the three hashes and
  `trust_config_version` are checked for form.
- **MEDIUM, a weaker OpenSSL check than `acquire`'s:** fixed. A private copy of OpenSSL must verify the built-in
  SLH-DSA vector (the same bytes as `release_tool`'s) and refuse its one-byte corruption with exit 1 and
  `Signature Verification Failure`. That copy is what runs. An always-yes wrapper is now refused (checked by hand).
- **MEDIUM, memory before the size checks:** fixed. The key file must be 1 byte to 64 KiB and the signature 2 to 1,024
  bytes, both checked before parsing. The primary key body is capped at 65,535 (the v4 fingerprint's length field).
- **r1 PARTIALs:** the guide now states the hashed-area scope, that an issuer ID alone is not relied on, the size
  limits, and the two rules stricter than `release_tool` (a 4,096-byte header cap and 12 length digits). `part()`
  keeps `slice`'s status.
- **Residual, accepted:** a process that can modify the private directory or the output tree while the script runs
  (the same user) is outside what this procedure protects against. Your machine is part of what you trust.

Tests: Gemini 87/87; the real release-2 build accepted and unpacked identically to `release_tool`.

## After r3: automated security review (2026-12-14)

The commit-time security review flagged the private copies of `gpgv` and `openssl` (MEDIUM). A binary whose library
search path is relative to itself (`$ORIGIN`, common in a self-built OpenSSL 3.5) would, once copied under `/tmp`,
look for its libraries in a directory others can write. **Accepted and fixed.** The tools now run where they are
installed, and each binary's SHA-256 is taken before its known-answer check and compared again before the real
verification, as in `release_tool`. The copies only protected against replacement by the same account during the
run, which was already a stated residual. Gemini 87/87 after the change.
