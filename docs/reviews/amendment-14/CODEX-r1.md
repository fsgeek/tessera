# Codex review r1 of Amendment 14 DRAFT r1 (2026-12-07)

Run: `codex exec --skip-git-repo-check -s read-only`, material inline (A14 r1, A9.5 285-340, Profile §5 396-445, Profile §15.9 1888-2010, CODEX-r1 of the decision). Verbatim below. Prompt: CODEX-r1-prompt.txt.

1. **HIGH — The amendment does not quote or replace every registered sentence it changes.**  
   > “Every registered sentence this amendment changes is quoted with its locator.”

   A14.1 abridges the A9.5 and Profile §5 authority sentences and gives only headings for R3 and R5. Quote in full and give explicit replacements for the single-key and compromise sentences in A9.5 and §5, the §5 successor sentence, R3’s single-key identity and acceptance rules, and R5’s root-of-trust, bootstrap, rotation, and loss-or-compromise rules wherever their meaning changes. Preserve the existing rule O, pinned `gpgv`, pre-execution check, R2 equalities, and TEST acquisition rules explicitly. “R3 unchanged” can describe the P-256 signature format for the initial pair. It cannot describe production acceptance or a future P-384 leg. R1’s unpack-after-R3 gate can stay if amended R3 contains the full acquisition predicate. **Fix the registered text.**

2. **HIGH — The closed manifest cannot express the promised SLH-DSA rotation as registered.**  
   > “A planned replacement of either key is named by a release signed by both current keys.”

   R2’s `release_key_successor` admits a 40-character uppercase v4 fingerprint or null. The new fingerprint is 64-character lowercase hex. Adding a manifest member also violates the closed schema, and R1 says no extra part carries authority. A14 leaves the authoritative location of the release-2 transition declaration unspecified as well. If rotation ships with A14, register the exact signed carrier, role, fingerprint encoding, and activation rule. State which pair signs the transition and which signs the next release, and retain R5’s requirement to match the acquired public key to the authorized fingerprint. “P-384 or stronger” leaves future acceptance undefined. **Prefer deferring planned rotation to a later amendment unless it is needed now. The initial transition still needs a defined carrier if continuity is retained.**

3. **HIGH — The checker upgrade can be counterfeited through the path it is supposed to secure.**  
   > “The relying-party guide and the service page say so, and tell checkers to update their acquirer from release 2, authenticated by digest.”

   A digest fetched from the same untrusted path as the checker authenticates nothing. After a P-256 break, a release-1 acquirer can accept a counterfeit release 2 containing a checker that claims to enforce both signatures. That checker can then accept anything. State how a relying party obtains and authenticates the expected checker digest independently of the candidate and P-256-only acquisition, or how an already trusted checker verifies the upgrade before execution. The candidate archive cannot supply the checker trusted to admit itself under R3. **Specify the trust path if the draft promises a secure upgrade. Otherwise limit the protection claim to parties already running an independently authenticated dual-policy checker.**

4. **HIGH — Release 1’s historical validity leaves the rollback rule ambiguous.**  
   > “Release 1 stays valid under its own single signature.”  
   > “There is no fallback to one signature.”

   A valid P-256 signature under the historical policy cannot identify the genuine release 1 after P-256 fails. A forged archive can also claim release number 1. Separately, a genuinely dual-signed release 2 can be replayed to a checker updating from release 3 if the checker still trusts that pair and has no minimum-version rule. Say that current acquisition under the dual policy refuses release 1 regardless of the candidate’s declared version. Describe historical verification in terms of retained authenticated bytes or an independently authenticated archive digest. **Narrow the freshness claim and state that older dual-signed releases can be replayed. Add a trusted version floor only if A14 promises rollback resistance.**

5. **HIGH — Authenticating release 1 establishes the old key’s identity, but does not establish that a later transition signed by it is genuine.**  
   > “A checker who authenticated release 1 thereby authenticates the second key.”

   A checker can authenticate release 1 while P-256 is sound, then first encounter a purported release 2 after P-256 falls. The attacker can name its own SLH-DSA key and produce both signatures under the resulting pair. “After P-256 is suspect” also assumes the checker learns about the break before trusting the transition. The continuity claim holds for a checker that authenticated and retained the genuine transition while the old signing authority was still trustworthy. **Prefer making independent bootstrap mandatory for the first acceptance of the SLH-DSA key. If continuity remains, narrow its guarantee and register it as a specific exception to R5’s release-delivered-key rule.**

6. **HIGH — The proposed out-of-band sources do not establish the stated independence or resolve disagreements.**  
   > “The fingerprint and the policy are published in at least two channels independent of the operational environment (today: ORCID, the Zenodo record, the DNSSEC-signed `_tessera-release-key.willay.org` TXT), and in a dated bootstrap record.”

   R5 expressly includes DNS in the operational environment. DNSSEC validation does not make that TXT record independent of the DNS authority. The excerpt also does not establish whether ORCID and Zenodo are independently controlled publication paths or whether one merely points to the other. Name two qualifying authoritative records and bind the same release role, lineage, activation point, algorithm, and fingerprint in each. Define where the checker obtains the public-key bytes and how it checks their fingerprint. If continuity and out-of-band records conflict, or qualifying records disagree, acquisition must stop pending authenticated resolution. State whether R5’s freeze-record binding and OpenTimestamps requirement apply to the new record. A timestamp can date the record without authenticating its author. **Specify the bootstrap and conflict rule. The common author can remain an explicit dependency.**

7. **HIGH — The revised compromise boundary is broader than the two-signature guarantee.**  
   > “Distribution compromise now requires compromise of **both** release keys, or of the environment in which both are used together.”  
   > “A compromised signing environment could therefore take both at one sitting.”

   A legacy checker still trusts one key. A substituted checker or bootstrap can bypass the genuine pair entirely. A malicious signing host could also copy the unlocked software key and obtain a P-256 signature over attacker-chosen bytes if the token authorizes that operation, without extracting its private key. **Narrow the claim:** an independently authenticated checker enforcing the genuine pair requires two valid signatures over the same archive. A break or compromise of one leg alone cannot supply the other signature under those assumptions. Describe the signing-host exposure in terms of what the host can obtain or authorize.

8. **MEDIUM — Either signing leg has a veto, and the amendment omits suspected compromise from its operative trigger.**  
   > “If either key is lost or unusable, no release is made under the remaining key alone. Loss recovery starts a separately authenticated release lineage, as R5 already provides, with both keys new.”

   Either leg’s loss, unavailability, or refusal can halt releases and block planned rotation. The common author’s unavailability can also halt them. With a sound bootstrap and an independently controlled other leg, one key holder cannot unilaterally authorize a release or successor. Preserve R5’s stop rule for compromise explicitly and say when suspected compromise triggers it. A recovery lineage needs fresh out-of-band authentication and a new dated bootstrap record, with no automatic migration or claim of continuity. **State the veto and recovery limits. A14 needs no availability mechanism if the author accepts the halt.**

9. **MEDIUM — The opening claims and release gate miss the transition’s actual failure modes.**  
   > “This would fool any checker who acquires a release after the break. Receipts already held with an already authenticated verifier are not affected.”  
   > “A rehearsal on the exact live-boot image: the OpenSSL provider present, key generation, signing and verification; a restore from each encrypted copy that reproduces the fingerprint and verifies a test signature.”

   A P-256 break enables counterfeit acquisition where P-256 is the sole authentication barrier. Independently authenticated archive bytes remain identifiable. Limit the historical claim to retained authenticated verifier and configuration bytes, with the receipt’s original evidence and verification assumptions still in force. The proposed tests exercise signature handling but can all pass while the bootstrap, checker upgrade, or release-1 downgrade remains broken. Require release-2 evidence for the actual pre-execution acquisition path, conflicting bootstrap records, a substituted checker, and rejection of release 1 on the dual-policy path. If rotation ships, exercise the successor transition and the one-key stop rule as well. Define the detached SLH-DSA file encoding, filename, and handling of extra bytes so the tests have a registered acceptance rule. **Narrow the prose and test the rules A14 adopts.**

**Verdict: sign after fixes.**
