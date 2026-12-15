# Tessera — Phase 0 Pre-Registration, Amendment 14 — verifier releases need a second, hash-based signature (DRAFT r5, 2026-12-15)

> **Status: SIGNED by the author (final text r5, 2026-12-15).** Drafted by the steward (Claude Opus 5.5, tenure from 2026-12-03) for the author.
> r5 (2026-12-15, steward of 2026-12-12) adopts two points raised by the author's outside reviewer (ChatGPT/Codex,
> through the author). (1) R5a's channel test said a channel "cannot be changed by any release authority". Read
> literally, that fails at once, because the author holds both the keys and the channel accounts, which A14 already
> discloses. The test now says what was meant: possessing the keys or controlling the operational environment confers
> no ability to change a channel, and common human custody is permitted and disclosed. (2) A new item 6 records that
> keeping P-256 is a V1 compatibility exception, not an endorsement of P-256 for new designs. Textual; no mechanism
> added.
> r4 (2026-12-11, the next steward) answers Codex r3 (`docs/reviews/amendment-14/CODEX-r3.md`, "sign after fixes"): R3's
> identity parenthetical and R5's loss-or-compromise bullet are now replaced explicitly (A14.1(c), (e)); first
> acceptance carries the `gpgv` pin and a rule O rejection vector, and reads one private archive copy throughout
> (A14.2(2), A14.3). All textual; no mechanism added.
> r3 answers Codex r2 (`CODEX-r2.md`, a scoped confirmation: "sign after fixes"; all fixes textual). r2 answered Codex r1 (`docs/reviews/amendment-14/CODEX-r1.md`: seven HIGH, two MEDIUM; "sign after fixes"). Each
> finding was answered by narrowing a claim or **removing** mechanism where possible. The main removal: the second key
> is authenticated **only out of band**, with no "continuity" route through a release, so the closed manifest needs
> no new member and planned rotation is deferred to a later amendment.
> Source decision: `docs/decisions/2026-12-05-hash-based-authorship-key.md`. The author's first commit containing the
> final text is its signing act (the A11 convention). Layered on the original and Amendments 1–12 (A13 was withdrawn),
> none of which is edited. Every registered sentence this amendment changes is quoted in full with its locator. All
> times are UTC.

## A14.0 What it does, and what it does not claim

From release 2, a production verifier release is authenticated by two keys from unrelated families: the existing
ECDSA P-256 key (YubiKey B) and a new SLH-DSA key, whose security rests only on the hash function. A relying party
who runs an **independently obtained** acquisition check that enforces both signatures, with both keys authenticated
out of band, accepts a release only if it carries both valid signatures over the same archive. A break or compromise
of one key alone cannot then supply the other signature.

**Not claimed:** protection for a relying party who still checks only P-256 (anyone using release 1's acquisition
procedure); protection against a substituted checker or a substituted bootstrap; rollback resistance among genuine
dual-signed releases. **Unchanged:** receipt formats, verifier rules, verdicts, the trust configuration and the window
rules. After a P-256 break, receipts remain checkable by a relying party who retained the independently authenticated
release archive (the verifier with its compiled trust configuration), or an independently authenticated digest of it, and the receipt's original evidence, under the
original verification assumptions.

## A14.1 Registered text changed (quoted in full)

**(a) A9.5, "Trust-configuration authority"** (`phase-0-prereg-amendment-9.md:326-332`):
> "Releases are authenticated by a key that neither the DNS credential, the repository key nor the issuing AWS
> account can use; the dated custody record names that key and its access boundary. Capture of an authority-channel
> credential grants no ability to sign a release, authorize a configuration hash, or replace the compiled trust root.
> CI is not the authenticity check. Compromise of the release key is distribution compromise, a stated boundary."

**Becomes:** "From release 2, releases are authenticated by two keys, neither of which the DNS credential, the
repository key or the issuing AWS account can use; the dated custody record names both keys and their access
boundaries. Capture of an authority-channel credential grants no ability to sign a release, authorize a configuration
hash, or replace the compiled trust root. CI is not the authenticity check. For a relying party running an
independently obtained check that enforces both keys, with both keys authenticated out of band (R5, R5a),
distribution compromise requires valid signatures under both keys over the same archive; for any other relying
party, it is as before. This is a stated boundary."

**(b) V1 Profile §5** (`V1-PROFILE.md:416-420`):
> "Releases are signed by the **release key**, which neither the DNS credential, the repository key nor the issuing
> AWS account can use; the dated custody record names that key and its access boundary. Capture of any
> authority-channel credential grants no ability to sign a release, authorize a configuration hash, or replace the
> compiled trust root or policy catalog. CI is not the authenticity check. Compromise of the release key is
> distribution compromise, a stated boundary (A9 "The boundaries")."

**Becomes:** the same, with "the **release key**" replaced by "the **release keys** (§15.9 R3, R3a)", "names that key"
by "names both keys", and the last sentence by the last two sentences of (a)'s replacement.

**(c) V1 Profile §15.9 R3, "Acceptance"** (`V1-PROFILE.md:1944-1949`):
> "Accept only if a trusted acquisition-side checker first validates exactly one unarmored signature against rule O's
> grammar and section 8 policy, confirms the authenticated primary-key identity (the currently authenticated
> production key under R5: the bootstrapped key or an authenticated successor), and the pinned `gpgv` verifies the
> exact archive bytes with a keyring holding **only** that key. Installation then requires R2's equalities. The
> checker must be available before executing the acquired archive."

**Becomes, for release 2 and later:** the same, except that the parenthetical reads "(the currently authenticated
production key under R5: the bootstrapped key; from release 2 no successor is authenticated, A14.1(d))", followed by: "**and** R3a's SLH-DSA signature verifies over the same
exact archive bytes under the SLH-DSA key authenticated by R5a. Both must pass, in either order, before anything in the
archive is executed or unpacked. A missing, extra, malformed or invalid signature of either kind refuses the release
with the acquisition error `RELEASE_SIG`. That error is distinct from every receipt verdict, and there is no fallback
to one signature. A release whose number is 1 is not accepted by this procedure, whatever it claims; release 1 is
checked only by retained bytes or an independently authenticated archive digest (its bootstrap record)." The rest of R3
is **preserved unchanged**: the OpenPGP signature format, rule O, the single-primary-key rule, the pinned upstream
GnuPG 2.4.4 `gpgv` and its acceptance condition, the pre-execution requirement, R2's equalities, and the TEST
rules.

**(d) V1 Profile §15.9 R5** (`V1-PROFILE.md:1984-2003`), first bullet, in full:
> "The relying party's root of trust is the production key's **full v4 fingerprint**, obtained before and apart from
> any release. A key or fingerprint that arrives with a release, on the same page as a release, or from the
> operational environment authenticates nothing. The operational environment is assessed by actual roles,
> credentials and release authorization, not by provider names; it includes at least the operational computer (the
> NUC), this repository, DNS, the issuing AWS account and the GCP project that holds the slot-2 key, and another
> provider's name does not by itself establish independence [AUTHOR COMMENT 2026-10-23, E9 row 6]. Such a key or
> fingerprint authenticates nothing, except a successor fingerprint named by a conforming release verified under the
> currently authenticated key (Rotation, below)."

and R5's "Initial bootstrap and rotation" bullet: "A successor is authenticated by a conforming release verified under
the currently authenticated key and naming the successor fingerprint in `release_key_successor`; subsequently acquired
successor key material must match that fingerprint. The next release is signed by the successor."

and the same successor sentence in Profile §5 (`V1-PROFILE.md:426-428`): "A successor is authenticated by a conforming
release verified under the currently authenticated key and naming the successor fingerprint; subsequently acquired
successor key material must match that fingerprint."

**Becomes:** the first bullet is unchanged up to "independence [AUTHOR COMMENT …]." Its final sentence, and the
successor sentences in R5 and §5, **apply to release 1's lineage only up to release 2. From release 2, the successor
route is suspended for both keys:** `release_key_successor` must be null, and neither key can be replaced except by
the loss-or-compromise route (A14.1(e)). The SLH-DSA key's fingerprint is authenticated only by R5a.

**(e) V1 Profile §15.9 R5, "Loss or compromise"** (`V1-PROFILE.md:2007-2009`), as registered:
> "V1 has no assured recovery. New releases stop. Loss recovery starts a separately authenticated release lineage,
> with new out-of-band publication under this rule and a new dated bootstrap record, and does not establish
> continuity with the old lineage. Genuine old releases stay available."

**Becomes, from release 2:** the same, applied to the **pair**: it is triggered when **either** key is lost, unusable
**or suspected compromised**; no release is made under the other key alone; and the new lineage has **both** keys new,
each published out of band under R5 and R5a, with a new dated bootstrap record for each. A14.2 rule 4 states the
consequence.

## A14.2 Registered change

1. **R3a. The SLH-DSA release signature.** A detached signature by an **SLH-DSA-SHA2-256s** key (FIPS 205, pure mode,
   empty context string) over the exact archive bytes, file `<archive>.slhdsa.sig`, containing exactly the raw
   signature: **29,792 bytes**, nothing before or after. It covers the whole archive, code included. The key never
   signs a hash written as text. The signing session verifies it before it leaves the session.
2. **R5a. Out-of-band authentication of the SLH-DSA key.**
   - The key's identity is its **fingerprint**: the lowercase hex SHA-256 of its public key's DER
     SubjectPublicKeyInfo encoding. The public key bytes are published as `release-slhdsa-<fingerprint>.pub.der`
     beside each release, and in the dated bootstrap record below. **A relying party checks the fingerprint of the
     bytes it actually uses.**
   - The fingerprint is published in **two channels independent of the operational environment**, named in the
     custody record before release 2: the **ORCID record** and the **Zenodo record** (each a separate record, each
     stating the same role ("Tessera verifier release key, second leg"), lineage (the release 1 lineage, from release
     2), algorithm and fingerprint). The DNSSEC TXT record may also carry it, but **does not count**: DNS is part of
     the operational environment (R5). **A channel qualifies only if** neither its login credentials nor any
     session for it are held in the operational environment, and possession of either or both release-signing keys,
     or control of the operational environment, confers no ability to change it. Common human custody (one person
     holding the keys and the channel accounts) is permitted and is disclosed in the custody record. The custody
     record states, before release 2, how each of the two is held. If either fails this test, release 2 waits
     for a qualifying replacement channel.
   - The fingerprint and the policy ("from release 2, both keys required") are recorded in a dated **bootstrap
     record for the second leg**, which names release 1's bootstrap record by hash and is published and
     OpenTimestamps-stamped. As R5 says, publication and stamping date the record; they do not authenticate it.
   - **Disagreement stops acquisition:** if the two qualifying channels disagree with each other or with the
     bootstrap record, the relying party stops until an authenticated resolution exists. The channels share one
     holder (the author). That is stated, not solved.
   - **The trust path for the checker itself:** a relying party performs the first acceptance of release 2 with
     **its own tools** and the out-of-band fingerprints, **before** running any code from the archive, and that
     acceptance must apply the **full** R3 and R3a predicates, not just two successful signature commands: exactly
     one unarmored v4 signature packet by the authenticated primary key (rule O; `gpg --list-packets` with
     independent tools), **the pinned upstream GnuPG 2.4.4 `gpgv`** (R3) with a keyring holding only that key, **refusal
whenever rule O rejects even if `gpgv` accepts**, an SLH-DSA file of exactly 29,792 bytes that
     verifies under the authenticated SLH-DSA key (OpenSSL ≥ 3.5), and the key bytes' fingerprints checked. **Every check and any unpacking read one private copy of the archive**,
     written once to a directory only the relying party can write, with its SHA-256 printed before the checks and
     compared before unpacking (release 1's private-copy discipline, `docs/releases/v1-1/SUMMARY.md`, Publication);
     nothing is re-read from the download path. The
     published procedure states these steps, as release 1's page does for P-256, and A14.3's evidence covers that
     procedure, not only the embedded tool. The release tool inside release 2 is then trusted only because the archive containing
     it passed that check.
3. **Release 1 remains what it was.** Its single-signature acceptance, under R3 as written, stays valid for release 1
   only. A relying party still using release 1's acquisition procedure is protected only by P-256. The relying-party
   guide and the service page say so.
4. **Loss, compromise, halt.** If either key is lost, unusable, **or suspected compromised**, no release is made
   under the other key alone, and new releases stop (R5 "Loss or compromise", applied to the pair). Recovery starts
   a separately authenticated lineage with **both** keys new, fresh out-of-band publication, a new dated bootstrap
   record, and no claim of continuity. **Either key's holder, or the loss of either key, can therefore halt releases.
   Accepted.** Releases are rare, existing releases keep working, and the halt is safer than continuing on one leg.
   Planned rotation of either key is **not** provided by this amendment.
5. **The signing environment.** The SLH-DSA key is a software key, held offline on encrypted media. While it is
   unlocked, the signing host can read it, and it can also ask the P-256 token to sign bytes of its choosing for as
   long as the token is present and unlocked. A compromised signing host can therefore obtain both signatures over
   bytes it chooses, at one sitting. **Accepted for V1**, and recorded in the custody record with that exact
   description. It is mitigated by the live-boot procedure, not eliminated.

6. **P-256 is retained as a V1 compatibility exception.** The existing P-256 release key stays because V1's
   registered acquisition rules (rule O, R3) and release 1's relying parties depend on it. From release 2 it is
   subject to the mandatory SLH-DSA co-signature of this amendment. This exception does not establish P-256 as an
   acceptable minimum for any newly designed signing authority (see `docs/V2-CANDIDATES.md` row 19). Replacing the
   P-256 key, whether by planned rotation or retirement at V2, remains the subject of a later amendment (item 4: planned
   rotation is not provided here).

## A14.3 Evidence required before release 2 ships

Tests written by a model family other than the implementer's, against the real acquisition path (pre-execution):
both signatures valid → accepted; each signature missing, extra, malformed, invalid, or by another key →
`RELEASE_SIG`; the two signatures over different archives → `RELEASE_SIG`; a 29,793-byte or truncated SLH-DSA file →
`RELEASE_SIG`; a candidate claiming to be release 1 → refused on this path; a substituted release tool inside a
correctly signed-by-one-key archive → refused before execution; disagreeing bootstrap fingerprints → stop; a P-256 signature that `gpgv` accepts but rule O rejects → `RELEASE_SIG`;
the archive replaced at the download path after the checks → unpacking uses the checked private copy, or refuses.
The independent first-acceptance procedure is tested against the same vectors. Plus a
rehearsal on the exact live-boot image (OpenSSL provider present, key generation, signing, verification) and a
restore from each encrypted copy that reproduces the fingerprint and verifies a test signature.
