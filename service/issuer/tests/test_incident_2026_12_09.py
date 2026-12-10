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


def _record_receives(loc, log):
    """Wrap each slot's receive to record (slot, number of messages) in order."""
    for slot, signer in loc.iss.signers.items():
        real = signer.receive

        def rec(n=10, _real=real, _slot=slot):
            out = _real(n)
            log.append((_slot, len(out)))
            return out
        signer.receive = rec


def test_receive_order_is_empty_gpg_then_kms_in_the_same_poll(monkeypatch):
    """Codex r1 finding 5: assert the sequence, not only the eventual signatures."""
    monkeypatch.setitem(SLOW, "sqs", 0)
    loc, _ = aws_wire("sqs")
    submit(loc, str(uuid.uuid4()))
    pipeline.poll(loc.iss)
    loc.workers["kms"].process()
    loc.iss.rng = PickLast()
    log = []
    _record_receives(loc, log)
    pipeline.poll(loc.iss)
    assert log[:2] == [("gpg", 0), ("kms", 2)], log


def test_a_slot_seen_empty_becomes_eligible_again_after_progress(monkeypatch):
    """Codex r1 finding 2: GPG is empty at first, then its response arrives while KMS stays busy. It must be read in
    the same drain, not only in the next poll."""
    import json
    monkeypatch.setitem(SLOW, "sqs", 0)
    loc, _ = aws_wire("sqs")
    _, rid = submit(loc, str(uuid.uuid4()))
    pipeline.poll(loc.iss)
    junk = json.dumps({"request_id": "req-" + "0" * 40, "status": "SIGNED", "sig_b64": "AAAA"})
    for _ in range(25):                          # KMS stays busy: three rounds of junk responses
        loc.workers["kms"].responses.send(junk)
    loc.iss.rng = type("R", (), {"randrange": lambda self, n: n - 1 if n > 1 else 0})()
    log, answered = [], [False]
    _record_receives(loc, log)
    gpg = loc.iss.signers["gpg"]
    real = gpg.receive

    def gpg_receive(n=10):
        out = real(n)
        if not answered[0]:                      # after the first (empty) read, GPG's answers arrive
            answered[0] = True
            loc.workers["gpg"].process()
        return out
    gpg.receive = gpg_receive
    pipeline.poll(loc.iss)
    assert log[0] == ("gpg", 0), log
    assert any(s == "gpg" and k > 0 for s, k in log), log
    jobs = {k: v for k, v in att(get(loc, rid))["jobs"].items() if "gpg" in k}
    assert jobs and all(v["sig_sha256"] for v in jobs.values()), jobs

