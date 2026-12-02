# Tessera — Phase 0 Pre-Registration, Amendment 13 — the GCP VPC Service Controls release gate becomes a dated obligation (DRAFT r1, 2026-11-30)

> **Status: WITHDRAWN 2026-12-02, never signed.** The perimeter was built and enforced instead
> (`docs/decisions/2026-11-30-vpc-sc-dry-run.md`), so the gate closed as registered. Kept as a record. Its A13.3 sentence
> "one capture yields one slot, not a receipt" was wrong: `docs/V1-CONTRACT.md` §3 says one controller holds both keys.
> **Was:** DRAFT, not signed. Drafted by the steward (Claude Opus 5.5, tenure from 2026-11-26) for the author.
> The author's first commit containing the final text is its signing act (the A11 convention). Layered on the
> original and Amendments 1–12, none of which is edited. Every registered sentence this amendment changes is quoted
> with its locator. All times are UTC.

## A13.1 The perimeter gate

**Registered text changed.** The freeze record's list "Before the first public verifier release (A10.4.2)"
(`formal/freeze-v1/FREEZE-RECORD.md:84-91`) includes, at line 90: "the GCP VPC Service Controls perimeter;". That
item is removed from the list for the first public verifier release and becomes the obligation in A13.2. No other
item on the list changes; the others are closed (`docs/V1-RELEASE-PROCEDURE.md`, "Before the first public verifier
release", and `docs/ceremony/CUSTODY-RECORD-release-key.md`).

**Why.**
- A VPC Service Controls perimeter exists only inside a GCP organization. The slot-2 project `tessera-slot2` has no
  parent organization (`gcloud projects describe`, 2026-11-30: empty parent; `gcloud organizations list`: none). It
  belongs to a consumer Google account created long before organizations existed. Creating an organization means a
  new Cloud Identity tenant for wamason.com; the author's attempt on 2026-11-30 did not complete (the domain token was
  published and visible to Google's resolvers, and Google still reported the domain unverified), and the console
  offered no way to see why.
- A protection that the person responsible cannot inspect or repair is not one the project can stand behind: a
  misconfigured perimeter would stop slot-2 signing with no operable path to fix it.
- The perimeter was a means to one property, "Stolen credentials alone then cannot sign" (runbook, design of
  2026-10-13). That property does not hold on either side as deployed (A13.3), so the gate protected a claim the
  system does not make.

## A13.2 The obligation that replaces it

Before the earlier of (a) a second relying party registering, and (b) issuance under the next window (A12.2), the
steward either puts `tessera-slot2`'s Cloud KMS key inside a VPC Service Controls perimeter, with a slot-2 signature
observed through it, or records in a dated owner decision why the principal restriction of A13.3 remains the stated
posture. Until then the release summary and the service page carry A13.3's statement.

## A13.3 What is stated publicly

The release summary and the service page say, in substance:

> Each signing key is restricted by principal, not by network. In AWS, only the signer role may use the key to sign,
> and every other principal is denied (checked against the deployed key policy, 2026-11-30); in GCP, only the slot-2
> signer's service account holds the signing role on its key. Anyone who obtains one signer's credentials, or an
> administrator able to change that key's policy or grant the role, can sign for that slot from anywhere. The two
> slots are in different providers under different credentials, so one capture yields one slot, not a receipt; such
> changes are management events that the trail records and detection watches. Capture of both is the case
> `docs/V1-CONTRACT.md` §3 already names.

## Not changed

The registered profile (`docs/V1-PROFILE.md:1435`) already says "Not a freeze item: the VPC Service Controls
perimeter"; it is not changed. The runbook was corrected to the deployed posture on 2026-11-30 (`f34bd48`); it is not
registered text.
