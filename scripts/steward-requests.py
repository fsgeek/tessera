"""Request lifecycle for the steward's daily check (handoff 2026-12-12, open work item 0(a); Codex r4 fixes).

Reads lifecycle log messages on stdin, from the issuer API's log group (upload -> frames, written when a request is
accepted) and the poller's (every later stage and state). Each input line is "<epoch-ms>\t<json message>". Prints one
line per request:
    <rid12> <first-seen UTC> <last-seen UTC> <state> [STUCK|FAILED|UNKNOWN-STATE]
then "requests: N, complete: C, refused: R, failed: F, open: O, stuck: S".

Requests still open at the last successful scan are carried in a state file (JSON {rid: [first-seen ms, state]}, the
state ACCEPTED or UNKNOWN, so an unknown state stays flagged after its event ages out), so a request
stays in view after its last event ages out of the lookback, and stays flagged STUCK while it is open. --state reads
the previous file; --out writes the new one. The caller installs --out only when the whole scan succeeded.

Exit codes: 0 nothing needs the steward; 3 a request is FAILED, STUCK or in an unknown state, or a lifecycle line is
damaged (a finding, reported once); any other code (2 for a bad state file or a parser error, 1 for anything uncaught)
is a failed scan and must hold the checkpoint.
A request is open if its last transition is not terminal (COMPLETE, REFUSED, FAILED), and STUCK if it is open and was
first seen at least STUCK_H hours ago. A normal request completes in 2-4 h (the Bitcoin evidence wait dominates). The
previous steward's check used 7 h, and that bound is kept.
Usage: steward-requests.py <now-epoch-s> <stuck-hours> [--state FILE] [--out FILE]
Only rids, times and known state names are printed. No text from the log reaches the report."""
import datetime, json, os, re, sys, time

TERMINAL = {"COMPLETE", "REFUSED", "FAILED"}
KNOWN = TERMINAL | {"ACCEPTED"}
RID = re.compile(r"[0-9a-f]{64}\Z")
LIFECYCLE = ("request_stage", "request_transition")
MS_MIN, MS_MAX = 1_600_000_000_000, 4_102_444_800_000        # 2020-09 .. 2100-01: anything else is malformed


class Bad(Exception):
    pass


def utc(ms):
    return datetime.datetime.fromtimestamp(ms / 1000, datetime.UTC).strftime("%Y-%m-%dT%H:%MZ")


def parse_line(line):
    """-> (ms, msg) for a lifecycle event, None for any other line; raises Bad for a damaged lifecycle line."""
    ts, tab, msg = line.partition("\t")
    if not any(e in line for e in LIFECYCLE):
        return None                                        # START/END/REPORT lines and other events
    try:
        ms = int(ts); m = json.loads(msg)
    except ValueError:
        raise Bad("unparseable lifecycle line")
    if not tab or not isinstance(m, dict):
        raise Bad("unparseable lifecycle line")
    if m.get("event") not in LIFECYCLE:
        return None                                        # the word appears inside another event's fields
    if not MS_MIN <= ms <= MS_MAX:
        raise Bad("lifecycle timestamp out of range")
    if not isinstance(m.get("rid"), str) or not RID.match(m["rid"]):
        raise Bad("malformed rid in a lifecycle event")
    if m["event"] == "request_transition" and not isinstance(m.get("to_state"), str):
        raise Bad("transition without a to_state")
    return ms, m


def run(argv):
    now_ms = max(int(argv[1]) * 1000, int(time.time() * 1000))   # never earlier than the moment of parsing
    stuck_ms = float(argv[2]) * 3600 * 1000
    opts = dict(zip(argv[3::2], argv[4::2]))
    reqs, damaged = {}, {}
    if opts.get("--state") and os.path.exists(opts["--state"]):
        with open(opts["--state"]) as f:
            prev = json.load(f)
        if not isinstance(prev, dict):
            raise Bad("state file is not an object")
        for rid, ent in prev.items():               # {rid: [first-seen ms, last known state]} (Codex r5)
            if not (isinstance(rid, str) and RID.match(rid) and isinstance(ent, list) and len(ent) == 2
                    and isinstance(ent[0], int) and MS_MIN <= ent[0] <= MS_MAX and ent[1] in ("ACCEPTED", "UNKNOWN")):
                raise Bad("malformed state file entry")
            reqs[rid] = {"first": ent[0], "last": ent[0], "state": ent[1], "state_ts": -1}
    for line in sys.stdin:
        line = line.rstrip("\n")
        if not line or line == "None":
            continue
        try:
            ev = parse_line(line)
        except Bad as e:                                   # a finding, reported once; holding the checkpoint on a
            damaged[str(e)] = damaged.get(str(e), 0) + 1   # bad line would fail every later run on the same line
            continue
        if ev is None:
            continue
        ms, m = ev
        r = reqs.setdefault(m["rid"], {"first": ms, "last": ms, "state": "ACCEPTED", "state_ts": -1})
        r["first"] = min(r["first"], ms); r["last"] = max(r["last"], ms)
        if m["event"] == "request_transition" and ms >= r["state_ts"]:
            r["state"] = m["to_state"] if m["to_state"] in KNOWN else "UNKNOWN"; r["state_ts"] = ms
    n = {"complete": 0, "refused": 0, "failed": 0, "open": 0, "stuck": 0}
    bad = False
    still_open = {}
    for rid, r in sorted(reqs.items(), key=lambda kv: kv[1]["first"]):
        flag = ""
        if r["state"] == "UNKNOWN":
            flag = " UNKNOWN-STATE"; bad = True; still_open[rid] = [r["first"], "UNKNOWN"]
        elif r["state"] in TERMINAL:
            n[r["state"].lower()] += 1
            if r["state"] == "FAILED":
                flag = " FAILED"; bad = True
        else:
            n["open"] += 1; still_open[rid] = [r["first"], "ACCEPTED"]
            if now_ms - r["first"] >= stuck_ms:
                n["stuck"] += 1; flag = " STUCK"; bad = True
        print(f"{rid[:12]} {utc(r['first'])} {utc(r['last'])} {r['state']}{flag}")
    for why, k in sorted(damaged.items()):
        print(f"DAMAGED lifecycle lines ({why}): {k}"); bad = True
    print(f"requests: {len(reqs)}, " + ", ".join(f"{k}: {v}" for k, v in n.items()))
    if opts.get("--out"):
        with open(opts["--out"], "w") as f:
            json.dump(still_open, f)
    return 3 if bad else 0


if __name__ == "__main__":
    try:
        sys.exit(run(sys.argv))
    except Bad as e:
        print(f"lifecycle input rejected: {e}"); sys.exit(2)
    except Exception as e:                                  # noqa: BLE001  any surprise is a failed scan, not a finding
        print(f"lifecycle parser error: {type(e).__name__}"); sys.exit(2)
