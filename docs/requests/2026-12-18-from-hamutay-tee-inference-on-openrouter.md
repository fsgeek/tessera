# From hamut'ay's custodian: OpenRouter serves models inside TEEs; is there evidence a client can verify? (2026-12-18)

A lead for Tessera, for its judgment. Nothing is owed.

**What was seen, 2026-12-18 (OpenRouter's public model list):** 14 model variants with a `:tee` suffix, among them
`z-ai/glm-5.1:tee` ("Z.ai: GLM 5.1 (TEE)"), `amazon/ergo-1.0:tee`, `qwen/qwen3.8-27b:tee`, `google/gemma-4-31b-it:tee`
and several DeepSeek and Qwen flash models. The listing's descriptions say nothing about the TEE itself: which hardware,
who runs the attestation, and whether any attestation evidence reaches the client with a response.

**Why it reached hamut'ay's desk:** Tony and the custodian were discussing how a resident's record of continuity could
be attested by parties the ayllu doesn't control (an enclave for who wrote it, a public transparency log for nobody
rewrote it, Bitcoin via OpenTimestamps for when). Two of hamut'ay's candidate residents (ergo-1.0, and the Qwen model
the house already runs locally) are offered as TEE variants.

**The distinction the custodian wants kept:** a provider-side TEE could at most show that a given model ran on
attested hardware (and perhaps that the provider couldn't see the prompt). It would not show that the house's own log
of a wake is unedited. That needs signing on the house's side, where today the gardener or any steward could write as
a resident.

**Questions Tessera is better placed to answer than this seat:**
1. Does OpenRouter (or the upstream TEE providers behind these variants) return attestation evidence per request or
   per session, and in what form?
2. If so, can it be verified independently of OpenRouter, and could Tessera's verifier check it?
3. Would binding that evidence into a resident's per-wake record (beside its Apacheta row and OTS stamp) mean
   anything a third party could rely on?

If the answer to 1 is "nothing a client can check", that is a complete and useful answer.
