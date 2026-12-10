"""Independent tests for pipeline.drain(iss, ...) under production worst-case budgets and queue conditions.

Properties covered:
1. An empty randomly-chosen first slot does not stop draining the other slot in the same poll.
2. Termination: stops when every slot has been seen empty since the last progress, when nothing could be read,
   or when the drain's time share / budget reserve is used up.
3. ILC-I6 ordering (oldest first across slots, tie interleaving) and non-starvation under a single-slot flood.
4. A slot seen empty early in a drain that later receives messages becomes eligible again after progress (same drain)
   and is not starved across polls.
"""
import json
import random
import uuid

import pytest

from tessera_issue import deadline, pipeline
from tessera_issue.service import POLL_BUDGET_S, POLL_RESERVE_S

from helpers import submit
from test_lifecycle import att, get
from test_lifecycle_confirm import SLOW, aws_wire


class FixedRng:
    """Deterministic rng whose randrange(n) always picks `index` clamped to [0, n - 1]."""

    def __init__(self, index):
        self.index = index
        self.calls = []

    def randrange(self, n):
        assert n >= 1
        pick = min(self.index, n - 1)
        self.calls.append((n, pick))
        return pick


class CyclingRng:
    """Deterministic rng cycling through a fixed sequence of choices, each reduced modulo n."""

    def __init__(self, seq):
        self.seq = list(seq)
        self.i = 0
        self.calls = []

    def randrange(self, n):
        assert n >= 1
        pick = self.seq[self.i % len(self.seq)] % n
        self.i += 1
        self.calls.append((n, pick))
        return pick


def _slot_index(iss, slot):
    return list(iss.signers).index(slot)


def _record_receives(iss):
    """Wrap each slot's receive() to record (slot, message_count) without changing request_worst_s."""
    seen = []
    for slot, signer in iss.signers.items():
        real = signer.receive

        def wrapped(max_messages=10, _slot=slot, _real=real):
            batch = _real(max_messages)
            seen.append((_slot, len(batch)))
            return batch

        signer.receive = wrapped
    return seen


def _submit_to_signing(loc, count=1):
    """Submit `count` requests and advance all of them to the 'signing' stage."""
    rids = []
    for i in range(count):
        r, rid = submit(loc, str(uuid.uuid4()), f"payload-{i}".encode())
        assert r.status == 202, r.body
        rids.append(rid)
    pipeline.poll(loc.iss)
    for rid in rids:
        rec = get(loc, rid)
        assert rec["stage"] == "signing", rec
    return rids


def _assert_one_receive_per_round_regime(iss, budget_s=POLL_BUDGET_S):
    """Confirm the test runs under production worst-case costs where only one receive fits per round."""
    slots = list(iss.signers.values())
    receive_worst = max(pipeline._queue_worst(s) for s in slots)
    handle_worst = max(pipeline._handle_worst(iss, s) for s in slots)
    assert receive_worst == deadline.AWS_WORST_S
    assert budget_s - POLL_RESERVE_S < receive_worst + handle_worst


def _send_flood(loc, slot, count):
    """Enqueue `count` valid JSON response messages directly onto `slot`'s response queue."""
    q = loc.workers[slot].responses
    for i in range(count):
        body = {"request_id": f"req-{i:040x}", "status": "REFUSED", "reason": "BAD_REQUEST"}
        q.send(json.dumps(body, sort_keys=True))


# ================================================================================================ 1 empty chosen slot
@pytest.mark.parametrize("ready_slot", ["kms", "gpg"])
def test_empty_chosen_slot_still_drains_other_slot_in_same_poll(ready_slot):
    """Under production worst-case budgets (1 receive/round), picking the empty slot first must not stop the drain
    from reading and recording the other slot's responses in the same poll."""
    empty_slot = "gpg" if ready_slot == "kms" else "kms"
    loc, _ = aws_wire(None)
    _assert_one_receive_per_round_regime(loc.iss)

    (rid,) = _submit_to_signing(loc, 1)
    assert loc.workers[ready_slot].process() == 2

    loc.iss.rng = FixedRng(_slot_index(loc.iss, empty_slot))
    receives = _record_receives(loc.iss)

    out = pipeline.poll(loc.iss)

    assert receives[0] == (empty_slot, 0)
    assert any(slot == ready_slot and count == 2 for slot, count in receives)
    assert out["drained"] == 2
    jobs = att(get(loc, rid))["jobs"]
    ready_jobs = [j for j in jobs.values() if j["slot"] == ready_slot]
    empty_jobs = [j for j in jobs.values() if j["slot"] == empty_slot]
    assert len(ready_jobs) == 2 and all(j["sig_sha256"] for j in ready_jobs)
    assert len(empty_jobs) == 2 and all(j["sig_sha256"] is None for j in empty_jobs)
    assert len(loc.workers[ready_slot].responses) == 0


def test_late_kms_responses_after_gpg_already_drained_advance_request_in_one_poll():
    """Production incident sequence: GPG answered and drained first; KMS answers later while GPG is empty.
    Even when rng chooses GPG first, KMS is drained and the request seals in that same poll."""
    loc, _ = aws_wire(None)
    _assert_one_receive_per_round_regime(loc.iss)

    (rid,) = _submit_to_signing(loc, 1)
    loc.workers["gpg"].process()
    out1 = pipeline.poll(loc.iss)
    assert out1["drained"] == 2
    assert get(loc, rid)["stage"] == "signing"
    assert len(loc.workers["gpg"].responses) == 0

    loc.clock.advance(60)
    loc.workers["kms"].process()
    loc.iss.rng = FixedRng(_slot_index(loc.iss, "gpg"))
    receives = _record_receives(loc.iss)

    out2 = pipeline.poll(loc.iss)

    assert receives[0] == ("gpg", 0)
    assert out2["drained"] == 2
    rec = get(loc, rid)
    assert all(j["sig_sha256"] for j in att(rec)["jobs"].values())
    assert rec["stage"] == "stamp"


def test_empty_chosen_slot_with_slow_sqs_still_makes_progress_within_budget():
    """With slow SQS (60 s/request), an empty first slot still fits inside the drain share, so the other slot
    is read and at least its oldest message is handled and acknowledged in the same poll without exceeding budget."""
    loc, _ = aws_wire("sqs")
    _assert_one_receive_per_round_regime(loc.iss)

    # Set up request in signing stage without triggering slow SQS delays yet.
    r, rid = submit(loc, str(uuid.uuid4()), b"slow sqs payload")
    assert r.status == 202
    pipeline.advance(loc.iss, get(loc, rid))
    assert get(loc, rid)["stage"] == "signing"
    loc.workers["kms"].process()

    loc.iss.rng = FixedRng(_slot_index(loc.iss, "gpg"))
    receives = _record_receives(loc.iss)
    t0 = loc.clock()

    out = pipeline.poll(loc.iss)

    elapsed = loc.clock() - t0
    assert receives == [("gpg", 0), ("kms", 2)]
    assert out["drained"] == 1
    assert elapsed <= POLL_BUDGET_S - POLL_RESERVE_S
    kms_sigs = [j["sig_sha256"] for j in att(get(loc, rid))["jobs"].values() if j["slot"] == "kms"]
    assert sum(bool(s) for s in kms_sigs) == 1

    # Next poll after visibility timeout drains the remaining KMS response.
    loc.clock.advance(600)
    out2 = pipeline.poll(loc.iss)
    assert out2["drained"] == 1
    kms_sigs = [j["sig_sha256"] for j in att(get(loc, rid))["jobs"].values() if j["slot"] == "kms"]
    assert all(kms_sigs)


# ================================================================================================ 2 termination
def test_drain_terminates_after_every_slot_seen_empty():
    """When all queues are empty (or after draining the only non-empty queue), drain stops as soon as every slot
    has been seen empty since the last progress rather than looping to max_batches."""
    loc, _ = aws_wire(None)
    _assert_one_receive_per_round_regime(loc.iss)

    loc.iss.rng = FixedRng(_slot_index(loc.iss, "gpg"))
    receives = _record_receives(loc.iss)
    out = pipeline.poll(loc.iss)
    assert out["drained"] == 0
    assert receives == [("gpg", 0), ("kms", 0)]

    # Now enqueue KMS responses only: empty gpg, non-empty kms (progress clears empty), then empty gpg, empty kms -> stop.
    (rid,) = _submit_to_signing(loc, 1)
    loc.workers["kms"].process()
    receives.clear()
    out2 = pipeline.poll(loc.iss)
    assert out2["drained"] == 2
    assert receives == [("gpg", 0), ("kms", 2), ("gpg", 0), ("kms", 0)]
    assert all(j["sig_sha256"] for j in att(get(loc, rid))["jobs"].values() if j["slot"] == "kms")


def test_drain_terminates_when_nothing_could_be_read_on_first_round():
    """If the first receive itself does not fit the remaining budget (OutOfBudget), drain returns 0 immediately
    without retrying across max_batches."""
    loc, _ = aws_wire(None)
    (rid,) = _submit_to_signing(loc, 1)
    loc.workers["kms"].process()
    loc.workers["gpg"].process()

    attempts = []
    for slot, signer in loc.iss.signers.items():
        real = signer.receive

        def wrapped(max_messages=10, _slot=slot, _real=real):
            attempts.append(_slot)
            return _real(max_messages)

        signer.receive = wrapped

    # Available = 50 - 10 = 40 s < AWS_WORST_S (73 s).
    d = deadline.Deadline(loc.clock, 50, POLL_RESERVE_S)
    with deadline.Installed(d):
        drained = pipeline.drain(loc.iss, max_batches=50, share_s=float("inf"))

    assert drained == 0
    assert len(attempts) == 1
    assert len(loc.workers["kms"].responses) == 2 and len(loc.workers["gpg"].responses) == 2


def test_drain_terminates_when_second_round_receive_cannot_be_read(monkeypatch):
    """After an empty first slot, if the next round's receive raises OutOfBudget (even while over() is still False),
    nothing could be read in that round and drain terminates immediately."""
    monkeypatch.setitem(SLOW, "sqs", 80)
    loc, _ = aws_wire("sqs")
    r, rid = submit(loc, str(uuid.uuid4()), b"second round oob")
    assert r.status == 202
    pipeline.advance(loc.iss, get(loc, rid))
    loc.workers["kms"].process()

    loc.iss.rng = FixedRng(_slot_index(loc.iss, "gpg"))
    attempts = []
    for slot, signer in loc.iss.signers.items():
        real = signer.receive

        def wrapped(max_messages=10, _slot=slot, _real=real):
            attempts.append(_slot)
            return _real(max_messages)

        signer.receive = wrapped

    # Start available = 160 - 10 = 150 s (>= 73). Round 1 (gpg, empty) takes 80 s -> available = 70 s
    # (still >= MIN_REQUEST_S = 60, so over() is False, but < AWS_WORST_S = 73 -> Round 2 raises OutOfBudget).
    d = deadline.Deadline(loc.clock, 160, POLL_RESERVE_S)
    with deadline.Installed(d):
        drained = pipeline.drain(loc.iss, max_batches=50, share_s=200)

    assert drained == 0
    assert attempts == ["gpg", "kms"]
    assert len(loc.workers["kms"].responses) == 2


def test_drain_terminates_when_time_share_exhausted_after_empty_receive(monkeypatch):
    """If an empty receive uses up share_s, drain stops immediately even though the other slot has not been read."""
    monkeypatch.setitem(SLOW, "sqs", 100)  # > DRAIN_SHARE * POLL_BUDGET_S (96.67 s)
    loc, _ = aws_wire("sqs")
    r, rid = submit(loc, str(uuid.uuid4()), b"share exhausted")
    assert r.status == 202
    pipeline.advance(loc.iss, get(loc, rid))
    loc.workers["kms"].process()

    loc.iss.rng = FixedRng(_slot_index(loc.iss, "gpg"))
    receives = _record_receives(loc.iss)

    out = pipeline.poll(loc.iss)

    assert out["drained"] == 0
    assert receives == [("gpg", 0)]
    assert len(loc.workers["kms"].responses) == 2


def test_drain_terminates_when_min_request_reserve_reached_after_empty_receive(monkeypatch):
    """If an empty receive leaves d.available() < MIN_REQUEST_S, over() stops the drain even with infinite share_s."""
    monkeypatch.setitem(SLOW, "sqs", 85)
    loc, _ = aws_wire("sqs")
    r, rid = submit(loc, str(uuid.uuid4()), b"min request reserve")
    assert r.status == 202
    pipeline.advance(loc.iss, get(loc, rid))
    loc.workers["kms"].process()

    loc.iss.rng = FixedRng(_slot_index(loc.iss, "gpg"))
    receives = _record_receives(loc.iss)

    # Available starts at 150 - 10 = 140 s; after 85 s empty receive, available = 55 s < MIN_REQUEST_S (60 s).
    d = deadline.Deadline(loc.clock, 150, POLL_RESERVE_S)
    with deadline.Installed(d):
        drained = pipeline.drain(loc.iss, max_batches=50, share_s=float("inf"))

    assert drained == 0
    assert receives == [("gpg", 0)]
    assert len(loc.workers["kms"].responses) == 2


def test_drain_terminates_mid_batch_when_time_share_exceeded(monkeypatch):
    """During a multi-message batch, the oldest message is always handled, and once share_s is used up
    drain stops before handling the remaining messages in that batch."""
    monkeypatch.setitem(SLOW, "dynamodb", 15)
    loc, _ = aws_wire("dynamodb")
    rids = []
    for i in range(2):
        r, rid = submit(loc, str(uuid.uuid4()), f"mid-batch-{i}".encode())
        assert r.status == 202
        pipeline.advance(loc.iss, get(loc, rid))
        rids.append(rid)
    loc.workers["kms"].process()  # 4 KMS responses queued

    loc.iss.rng = FixedRng(_slot_index(loc.iss, "kms"))
    d = deadline.Deadline(loc.clock, POLL_BUDGET_S, POLL_RESERVE_S)
    with deadline.Installed(d):
        # One message's handling does multiple DynamoDB calls (>= 45 s > share_s = 30 s).
        drained = pipeline.drain(loc.iss, max_batches=50, share_s=30)

    assert drained == 1
    assert len(loc.workers["kms"].responses) == 3


# ================================================================================================ 3 ILC-I6 & flood
@pytest.mark.parametrize("older_slot", ["kms", "gpg"])
@pytest.mark.parametrize("first_choice", [0, 1])
def test_messages_handled_oldest_first_across_slots(older_slot, first_choice):
    """ILC-I6: when both slots are received in the same round, messages are handled strictly oldest first
    by SQS SentTimestamp regardless of which slot was chosen first."""
    newer_slot = "gpg" if older_slot == "kms" else "kms"
    loc, _ = aws_wire(None)
    (rid,) = _submit_to_signing(loc, 1)

    loc.workers[older_slot].process()
    loc.clock.advance(60)
    loc.workers[newer_slot].process()

    handled = []
    for slot, signer in loc.iss.signers.items():
        real_ack = signer.ack

        def wrapped_ack(handle, _slot=slot, _real=real_ack):
            handled.append(_slot)
            return _real(handle)

        signer.ack = wrapped_ack

    loc.iss.rng = FixedRng(first_choice)
    # Large budget admits both receives in one round so cross-slot sorting governs handling order.
    d = deadline.Deadline(loc.clock, 2000, POLL_RESERVE_S)
    with deadline.Installed(d):
        drained = pipeline.drain(loc.iss, max_batches=50, share_s=float("inf"))

    assert drained == 4
    assert handled == [older_slot, older_slot, newer_slot, newer_slot]


def test_equal_sent_timestamps_interleave_slots_under_tight_share():
    """When both slots have messages with equal SentTimestamp, handling interleaves the slots instead of letting
    one slot's full batch precede the other's."""
    loc, _ = aws_wire(None)
    (rid,) = _submit_to_signing(loc, 1)

    # All responses sent at the exact same timestamp: 10 on gpg (flood) and 2 on kms.
    _send_flood(loc, "gpg", 10)
    loc.workers["kms"].process()

    handled = []
    for slot, signer in loc.iss.signers.items():
        real_ack = signer.ack

        def wrapped_ack(handle, _slot=slot, _real=real_ack):
            handled.append(_slot)
            loc.clock.advance(10)  # each handled message consumes 10 s
            return _real(handle)

        signer.ack = wrapped_ack

    loc.iss.rng = FixedRng(_slot_index(loc.iss, "gpg"))
    d = deadline.Deadline(loc.clock, 2000, POLL_RESERVE_S)
    with deadline.Installed(d):
        # share_s = 20 s stops after 2 messages (at t=20 >= 20).
        drained = pipeline.drain(loc.iss, max_batches=50, share_s=20)

    assert drained == 2
    assert set(handled) == {"kms", "gpg"}


@pytest.mark.parametrize("flood_slot", ["gpg", "kms"])
def test_continuous_flood_on_one_slot_does_not_starve_other_slot(flood_slot):
    """Under production 1-receive/round budgets, a persistent flood on one slot that never empties must not
    starve responses waiting on the other slot."""
    other_slot = "kms" if flood_slot == "gpg" else "gpg"
    loc, _ = aws_wire(None)
    _assert_one_receive_per_round_regime(loc.iss)

    (rid,) = _submit_to_signing(loc, 1)
    loc.workers[other_slot].process()  # 2 real responses on other_slot
    _send_flood(loc, flood_slot, 40)

    # Advance clock slightly on each handled message so each poll's drain hits its share long before
    # the flood can ever be exhausted.
    for signer in loc.iss.signers.values():
        real_ack = signer.ack

        def tick_ack(handle, _real=real_ack):
            loc.clock.advance(12)
            return _real(handle)

        signer.ack = tick_ack

    loc.iss.rng = random.Random(20261209)
    for _ in range(10):
        # Top up the flood queue before every poll so flood_slot never becomes empty.
        if len(loc.workers[flood_slot].responses) < 30:
            _send_flood(loc, flood_slot, 30)
        pipeline.poll(loc.iss)
        other_jobs = [j for j in att(get(loc, rid))["jobs"].values() if j["slot"] == other_slot]
        if all(j["sig_sha256"] for j in other_jobs):
            break

    other_jobs = [j for j in att(get(loc, rid))["jobs"].values() if j["slot"] == other_slot]
    assert all(j["sig_sha256"] for j in other_jobs)
    assert len(loc.workers[flood_slot].responses) > 0


# ================================================================================================ 4 empty-then-arrived
@pytest.mark.parametrize("late_slot", ["kms", "gpg"])
def test_slot_seen_empty_early_in_drain_then_receiving_messages_is_drained_in_same_poll(late_slot):
    """If a slot is seen empty in round 1 and receives messages later during that same drain while the other slot
    makes progress, it becomes eligible again and is drained in that same poll without waiting for the next poll."""
    busy_slot = "gpg" if late_slot == "kms" else "kms"
    loc, _ = aws_wire(None)
    _assert_one_receive_per_round_regime(loc.iss)

    (rid,) = _submit_to_signing(loc, 1)
    loc.workers[busy_slot].process()  # only busy_slot has responses when poll 1 starts

    # Once busy_slot's first message is acked in poll 1 (after late_slot was seen empty in round 1),
    # late_slot's worker produces its 2 responses.
    injected = False
    real_ack = loc.iss.signers[busy_slot].ack

    def ack_and_arrive(handle):
        nonlocal injected
        real_ack(handle)
        if not injected:
            injected = True
            loc.workers[late_slot].process()

    loc.iss.signers[busy_slot].ack = ack_and_arrive

    # Poll 1 picks late_slot first (empty), drains busy_slot (progress clears empty), then drains late_slot in the
    # same poll and finishes signing.
    loc.iss.rng = FixedRng(_slot_index(loc.iss, late_slot))
    receives = _record_receives(loc.iss)
    out1 = pipeline.poll(loc.iss)
    assert injected
    assert receives == [(late_slot, 0), (busy_slot, 2), (late_slot, 2), (late_slot, 0), (busy_slot, 0)]
    assert out1["drained"] == 4
    assert len(loc.workers[late_slot].responses) == 0
    assert len(loc.workers[busy_slot].responses) == 0
    rec = get(loc, rid)
    assert all(j["sig_sha256"] for j in att(rec)["jobs"].values())
    assert rec["stage"] == "stamp"


@pytest.mark.parametrize("late_slot", ["kms", "gpg"])
def test_slot_seen_empty_in_poll1_is_eligible_again_in_poll2_despite_ongoing_flood(late_slot):
    """A slot seen empty in round 1 of poll 1 whose messages arrive while the other slot's flood exhausts poll 1's
    time share must be back in the full candidate pool on poll 2 and not starved across polls."""
    busy_slot = "gpg" if late_slot == "kms" else "kms"
    loc, _ = aws_wire(None)
    _assert_one_receive_per_round_regime(loc.iss)

    (rid,) = _submit_to_signing(loc, 1)
    _send_flood(loc, busy_slot, 30)

    # Consume share on busy_slot handling and inject late_slot's responses mid-poll-1.
    injected = False
    for slot, signer in loc.iss.signers.items():
        real_ack = signer.ack

        def slow_ack(handle, _slot=slot, _real=real_ack):
            nonlocal injected
            _real(handle)
            loc.clock.advance(15)
            if _slot == busy_slot and not injected:
                injected = True
                loc.workers[late_slot].process()

        signer.ack = slow_ack

    # Poll 1: picks late_slot (empty), then busy_slot flood eats the entire drain share.
    loc.iss.rng = FixedRng(_slot_index(loc.iss, late_slot))
    out1 = pipeline.poll(loc.iss)
    assert injected and out1["drained"] > 0
    assert len(loc.workers[late_slot].responses) == 2
    assert len(loc.workers[busy_slot].responses) > 0

    # Poll 2: even with busy_slot still flooded, late_slot must be in the 2-slot candidate set from round 1.
    rng2 = CyclingRng([_slot_index(loc.iss, busy_slot), _slot_index(loc.iss, late_slot)])
    loc.iss.rng = rng2
    # Keep poll 2's share big enough for at least 2 rounds, or verify across polls with alternating rng.
    out2 = pipeline.poll(loc.iss)
    assert rng2.calls[0][0] == 2  # both slots are candidates again at the start of poll 2
    # If poll 2 picked busy_slot on round 1 and hit share, poll 3's next choice picks late_slot.
    late_jobs = [j for j in att(get(loc, rid))["jobs"].values() if j["slot"] == late_slot]
    if not all(j["sig_sha256"] for j in late_jobs):
        _send_flood(loc, busy_slot, 20)
        pipeline.poll(loc.iss)
    late_jobs = [j for j in att(get(loc, rid))["jobs"].values() if j["slot"] == late_slot]
    assert all(j["sig_sha256"] for j in late_jobs)
    assert out2["drained"] > 0
