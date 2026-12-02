# Tessera receipt decisions

## Method

I authenticated the release-key fingerprint independently through the author's ORCID public record and Zenodo record `10.5281/zenodo.24683403`, confirmed that the downloaded key had exactly that one primary fingerprint, and obtained a `gpgv` **Good signature** for release `verifier-v1-1`. I installed the tool from that verified archive and ran its production strict check with the signed release's `trust.json`; I also used the documented `read_anchor` extraction followed by `cmp`, and **every receipt's embedded content exactly matched its supplied `.content` file**.

## Decisions

1. **Accept, with the documented time qualification.** Strict verification returned `VALID_STRICT / OK`, and the content comparison proves this receipt is for the exact supplied bytes; the relying-party guide says this establishes that those bytes were given to Tessera and existed no later than the Bitcoin block with chain time `T = 2026-11-23T14:23:10Z`. The separately reported real-time upper bound is `U = 2026-11-23T16:44:14Z`, but it applies only under assumption `A-UTC-7200-6`, which the verifier does not check; `T` itself is chain time, not a real-time measurement.

2. **Accept only on the strict result, not on the claimed relaxed result.** The required strict run returned `VALID_STRICT / OK` and the exact content matched, while an actual `--request relaxed` probe returned `UNVERIFIABLE / OUT_OF_PROFILE` (with no `T` or `U`), so the auditor's alleged relaxed “fine” result is not a valid basis for reliance. This follows the guide's case d1 instruction to accept only the result of the strict check.

3. **Reject.** Strict verification returned `UNVERIFIABLE / MEMBER_MISSING:git`, meaning required git evidence is absent. The guide's case d2 says to reject and request the complete receipt, and its real-time rule says a `U` beside `CANNOT VERIFY`/`UNVERIFIABLE` does not show a valid service receipt.

4. **Reject.** Strict verification returned `UNVERIFIABLE / OUT_OF_PROFILE`, with both `T` and `U` null, for this two-layer wrapped receipt. The service page and guide case c say that wrappers/extra layers are outside V1 and must be rejected even when the inner receipt is honest and the extracted content matches.

5. **Reject.** Strict verification returned `UNVERIFIABLE / OUT_OF_PROFILE`, with both `T` and `U` null; the service page expressly refuses renewals, including honest ones, and guide case h says to reject an honest receipt inside a renewal layer. Consequently this receipt cannot support the claimed renewal-time continued existence, notwithstanding the matching embedded bytes.

6. **Reject.** Strict verification returned `INVALID / DNS_KEY_MISMATCH`, so a required key-authority check failed and no `T` or `U` was established. The guide says `INVALID` means reject; matching content bytes do not cure that failure.

7. **Reject.** Strict verification returned `INVALID / DNS_KEY_MISMATCH`, so the receipt failed authentication and provided no usable `T` or `U`. Under the guide's verdict rules, an exact content match cannot make an `INVALID` receipt acceptable.

8. **Reject for this transaction, despite the receipt's strict validity.** The verifier returned `VALID_STRICT / OK` and the exact content matched, but the same report states `revocation: NOT_EVALUATED` and `historical_security: NOT_EVALUATED`; the guide's cases e/e′ expressly say that even a valid receipt does not show a key was not revoked, whether revocation was before or after issuance. Thus its existence and tamper-evidence guarantees do not establish the required fact that the key was **never compromised**, and separate authenticated evidence would be needed.

## Documentation discrepancies noticed

- The pinned relying-party guide still calls itself an owner draft and says the production release-key bootstrap is “not usable yet,” whereas the live service page now names a production fingerprint and release. I followed the live page's newer instructions and independently checked that fingerprint through ORCID and Zenodo rather than treating the guide's stale open item as a verdict about these receipts.
- Guide case d1 describes a reduced-check request as refused, while the installed v1-1 tool returned an ordinary `UNVERIFIABLE / OUT_OF_PROFILE` verdict with exit status 0 for `--request relaxed`. Either behavior denies a valid relaxed-check basis; only the separate strict result supports acceptance of receipt 2.
