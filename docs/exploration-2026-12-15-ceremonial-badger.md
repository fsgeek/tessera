# The Ceremonial Badger — Designing Evidence for an Adjudicator Eighty Years Hence

15 December 2026 · An exploration by Codex from a conversation with Tony Mason.
The proposed audit is open. This note changes no V1 claim or release condition.

## A contract arrives in 2106

Two people disagree about a contract. One produces a copy, a Tessera receipt and a
box of records kept since 2026. The other says the contract was manufactured last
week. By now a schoolchild can produce a convincing 2026 signature. Tessera has
disappeared. Nobody wants to run the software in the box.

What could an adjudicator reasonably conclude from what was presented?

Tony calls this reader the ceremonial badger, after the witness with an appointment
at an uncertain tomorrow in [The Office of Necessary Forgetting](https://wamason.com/ayllu/the-office-of-necessary-forgetting/).
Eighty years is a way of getting our assumptions about available tools and trusted
institutions out of the way. It supplies no prediction about the life of an algorithm.

## Where the audit changed direction

I began the [Amendment 14 review](reviews/amendment-14/2026-12-15-audit-and-disposition.md)
by imagining a reader in 2032 who needed to authenticate a downloaded verifier.
Tony said he would ask his AI to write another one. He had always regarded clear
publication of the format as Tessera's contribution. A regular customer, he said,
should acquire and preserve the schema.

My example had quietly made the survival of our implementation a condition of the
reader's success. Once we took it away, a harder question emerged. How would the
reader know which rules applied, which historical facts those rules took as inputs,
and why to believe the copies supplied by one party to a dispute?

Tony put the distinction this way.

> Cryptographers ask *what is possible* while adjudicators ask *what is more likely*.

The working question we arrived at was **how much does the evidence constrain the
space of plausible alternative histories?**

## Which histories can the evidence distinguish?

Return to the contract. Imagine the adjudicator obtains a second box from an
archive whose records show it took custody in 2028. Inside is a copy of the same
Bitcoin block to which the receipt points.

| Possible history | What would help distinguish it? | What remains open? |
|---|---|---|
| Someone invented the block last week. | The archived copy agrees with the presented block, and its custody history is credible. | Could the archive have been altered or dated incorrectly? |
| The block is old, but someone attached a different contract to it last week. | Reconstruct every step from the exact contract bytes to the commitment in the block. Look for an early independent copy of the contract or receipt. | Could later discoveries allow different bytes to fit the old commitment? |
| The exact document existed in 2026, but one party never agreed to it. | Examine each party's signature, authority and contemporaneous records of assent. | Tessera can bind bytes containing a bad party signature just as faithfully as a good one. |
| Someone used keys they controlled to pose as Tessera in 2026. | Compare the preserved service-key statements with independent contemporary records of which keys Tessera used. | V1 allows fresh receipts under substitute keys if both authority channels were captured. |

The last two cases come directly from the [registered contract scenarios](phase-0-prereg-amendment-9.md#L186)
and the [author's decision to omit the service-key listing](decisions/2026-10-19-listing-cut.md#L16).
Even a perfect reproduction of a V1 verdict leaves these questions worth asking.

The date of the second box matters. Evidence of custody in 2028 may weigh strongly
against fabrication in 2106 while doing little to settle a dispute between two dates
in 2026. V1 itself distinguishes existence before a block from an estimate in UTC.
The latter depends on an [explicit assumption about the block clocks](V1-CONTRACT.md#L30).

## What replication might buy

Tony observed that even if rewriting the entire Bitcoin chain became trivial, doing
so would leave copies elsewhere untouched. A future adjudicator might find fragments
in records kept for entirely unrelated purposes.

Suppose twelve libraries agree about a block. All twelve might have downloaded
yesterday's reconstruction from the same source. Or each might have acquired it
decades ago and subsequently kept its own records through successive migrations.
The count is identical. The second history gives a recent substitution more to explain.
Both histories could preserve the same error present at the source.

That suggests preserving evidence of **when copies parted company**. A dated
accession record, a migration log or a contemporary publication quoting the block
hash may help. A disconnected disk whose origin nobody can establish leaves much
more room for doubt. And copies of a block alone cannot repair a lost link between
the block and the particular bytes in dispute.

## What should go in the first box?

Here is my proposed starting inventory for an audit. Whether a recipient can
actually assemble it from the published materials remains to be tested.

| Preserve | Question the reader should be able to answer |
|---|---|
| Original bytes, receipt and supporting proofs, including any detached material | What exactly was presented, and can I follow the links to the historical record? |
| Versioned schema, [encoding rules](../formal/p8/ENCODING-V1.md), [verification profile](V1-PROFILE.md) and applicable amendments | Which exact bytes were signed, what checks applied and what did a pass mean? |
| The precise [trust configuration](V1-PROFILE.md#L1702) used for the assessment, including block hashes and trusted public keys with their applicable dates | Which historical inputs did that assessment rely on? |
| Independently acquired evidence identifying the authentic versions of those materials, with dates and custody history | Why should I accept these rules and inputs as the ones in use then? |
| Contemporary assessment and later evidence of compromises, corrections or renewed witnessing, each dated separately | What could a reader conclude then, and what has since changed? |

One concrete reason to keep the exact configuration is that [adding a trusted
block hash](V1-PROFILE.md#L607) can change which block qualifies. A later reader
may obtain a different time from the same receipt. Keeping both sets of inputs
lets the reader explain the difference. V1 gives **no receipt verdict** if the trust
configuration cannot be authenticated. Even a successful check leaves historical
security and revocation [unevaluated](V1-CONTRACT.md#L33).

## A proposed experiment

The [December dead-service test](tests/dead-service-2026-12/README.md) showed that
the published verifier could check three cases offline. Take away the verifier too.

1. Have a recipient assemble the box using only what was available to them. Record
   anything they had to request privately, infer or fetch from a live service.
2. Give the box to an independent implementer without the reference code, expected
   answers or access to Tessera's authors. Ask for a checker and a written account
   of the evidence for each conclusion. Record every ambiguity before comparison.
3. Include a genuine receipt containing a bad party signature, a receipt checked
   with two different sets of trusted block hashes, and a copy with the evidence
   authenticating the trust configuration removed. Register the expected distinctions
   before the run.
4. Compare the original and reconstructed results, including reasons, dates and
   refusals. For each disagreement, locate the missing evidence, ambiguous rule or
   implementation error. Agreement can still reflect a shared mistake in the rules.

Keep two questions on the final page. **Can the reader reproduce the 2026 assessment?**
**Given everything learned since, what does the reader believe happened?**

The most interesting successful outcome may be a reader who can reproduce our
answer exactly and show us, with evidence we never had, why we were wrong.
