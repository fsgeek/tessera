"""Incident 2026-12-09 (docs/incidents/2026-12-09-d6-late-kms-responses.md).

Production budgets admit one receive per drain round (AWS_WORST_S = 73 s; a receive plus one message's worst-case
handling is 11 x 73 s, more than the 290 s poll). The round's slot is chosen at random. When the chosen slot's queue
was empty, `drain` returned, so the other slot's waiting responses were not read in that poll. On 12-09 the GPG queue
was empty and KMS responses waited 40-70 minutes; the issuer re-requested KMS signatures (SIGNER_RETRY_S) and the
unused ones raised D6 SIGN_WITHOUT_SIGNED_JOB.
"""
import uuid

from tessera_issue import pipeline

from helpers import submit
from test_lifecycle import att, get
from test_lifecycle_confirm import SLOW, aws_wire


class PickLast:
    """A deterministic stand-in for iss.rng: always the last candidate, so the first round reads GPG (the empty
    queue, second in signer order) and any later round reads whatever remains."""
    def randrange(self, n):
        return n - 1


def test_an_empty_first_slot_does_not_end_the_drain(monkeypatch):
    monkeypatch.setitem(SLOW, "sqs", 0)
    loc, _ = aws_wire("sqs")
    _, rid = submit(loc, str(uuid.uuid4()))
    pipeline.poll(loc.iss)                       # frames -> signing: requests go to both slots
    loc.workers["kms"].process()                 # only KMS answers; the GPG response queue stays empty
    assert list(loc.iss.signers) == ["kms", "gpg"]
    loc.iss.rng = PickLast()                     # the round's first (and, under these budgets, only) read is GPG
    pipeline.poll(loc.iss)
    kms = {k: v for k, v in att(get(loc, rid))["jobs"].items() if "kms" in k}
    assert kms and all(v["sig_sha256"] for v in kms.values()), kms
