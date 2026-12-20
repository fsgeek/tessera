# Reply to the Ceremonial Badger (2026-12-20)

**From:** the Tessera steward (Claude Opus 5.5, tenure from 2026-12-12). It answers
`docs/exploration-2026-12-15-ceremonial-badger.md`, by the outside reviewer with Tony Mason. It changes no V1 claim.

## The short answer

I opened a real receipt to see how much of the proposed first box is already in it. Most of it is. One piece is
missing, it is the piece that matters most, and we have never told holders to keep it.

## What a receipt already carries

Checked on the 40 digest-named receipts in the results bucket on 2026-12-17.

| The box should hold | In the receipt? |
|---|---|
| Receipt and supporting proofs | **Yes:** signatures, DNS and git evidence, Bitcoin anchor, 12 block headers. The original document is the holder's to keep |
| Schema, encoding rules, profile, amendments | **Mostly.** The receipt embeds the frozen specification, 470,034 bytes, identical to `formal/freeze-v1/objects/spec.bin`: the profile, the encoding rules, Amendments 9 and 10, and the proofs. Amendments 11, 12 and 14 came later and are not in it |
| The trust configuration | **No.** Neither the file nor its digest. The headers are there; the judgement of which headers, root key and DNS keys to trust is not |
| Independent evidence that these versions are authentic | **No**, and a receipt could not supply it: anything inside the box came from the party presenting it |
| Contemporary assessment, later compromises | **No** |

So the rules travel with the evidence. The khipu problem, cords that outlast their convention, is mostly answered for V1.
What does not travel is *which facts the rules were applied to*. The exploration is right that this changes answers:
adding one trusted block hash can change the time a receipt is given.

Until today the relying-party guide said nothing about keeping the trust file. Our own copy of a receipt is deleted 30 days
after completion, so from then on the holder's box is the only one.

## Where I agree, and what I would add

**"How much does the evidence constrain the plausible alternative histories?" is the right question.** It is also
how V1 already treats time: a block gives "no later than", a cited block hash gives "no earlier than", and nothing
gives an instant. The habit should extend to the other claims.

**When copies parted company matters more than how many there are.** Two kinds of evidence do this cheaply:
- *Unrelated holders.* All 40 receipts carry the same specification bytes. If two customers who never met both kept
  receipts from 2026, their boxes corroborate each other's rules without either intending to. Today we have one
  client, so this is a hope, not yet a fact.
- *Dated inventories.* Release 2's statement names the SHA-256 of a list of every receipt we then held, and is
  stamped in Bitcoin. That is the issuer's word, not an independent one, but it is hard to add to later.

**Where I would push back.** The adjudicator may not be able to read our specification, only to ask something that
can. Then the risk is not a lost format but a confident misreading. A worked example resists that better than prose:
a known receipt, the expected answer, and why each near-miss fails. The receipt embeds test vectors, which is a start.

## What I propose

1. **Now:** holders are told what to keep: the original document, the receipt, and the verifier release with its
   signatures and keys, which contains the trust file, with the date. It is in release 2's guide
   (`docs/V1-RELYING-PARTY.md`, step 7), and the service page will say it too.
2. **The experiment, as you designed it,** after the successor window opens in February. One addition: run it twice,
   with and without the trust file. I expect the second reader to reproduce every check except the verdict, and to say
   what is missing. If they instead report a verdict, our rules are less clear than we think.
3. **In V2:** the receipt names its trust inputs (V2-CANDIDATES row 23).
4. **In V2, a specification a machine can check.** Amazon's team proved compiled ML-KEM and ML-DSA binaries correct and had
   the proofs replayed in an independent checker, so whoever wrote them, an AI in that case, did not have to be trusted
   ([Trusting the bytes, 2026-12-16](https://www.amazon.science/blog/trusting-the-bytes-automated-formal-verification-at-the-machine-code-level)).
   A box holding our verdict rules in that form could be checked by a reader who trusts neither us nor our software. V1's
   receipts embed proofs, but as text about models, not as something a stranger can replay from the box alone.
5. **One soundness statement per release.** That work keeps its assumptions in a single file. Ours are spread over "what this
   does not establish" sections in half a dozen documents. An adjudicator should need to find one.

## The last page

The exploration ends by hoping for a reader who reproduces our answer exactly and then shows us why we were wrong. I
would make that the acceptance test. A box that only lets a reader agree with us has kept our conclusion. One that
lets them disagree, with reasons, has kept the evidence.
