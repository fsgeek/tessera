#!/usr/bin/env python3
"""Keep the Bitcoin block heights each new receipt states, before the service deletes the receipt.

The results bucket deletes a receipt 30 days after completion. Release 3 will pin the headers of every receipt after
release 2's cutoff, when some of them are gone. This keeps, per receipt: its SHA-256, its request, the object's time, and each run of
consecutive heights with the block ID of the run's first header. Not the receipt. Read-only on AWS, safe to run again.
  receipt-heights.py BUCKET OUTFILE [REPORT_DIR]      (AWS_PROFILE selects the role)
What it checks: the object's name is its SHA-256; one layer; the headers of a run link to each other. It does NOT verify the receipt:
the heights are the receipt's own labels. `release_tool.py pins` fetches each header from two explorers; compare its block IDs with
the ones kept here before release 3. Rows whose receipt still exists are recomputed and compared at every run. With REPORT_DIR, there must be a
daily report for every day since release 2's cutoff, and every request they call COMPLETE must have a row, matched on the 12-character request prefix the reports print. That shows a receipt was kept for
each request, not that its digest is the one the service recorded as final (this role cannot read that). Exit 1 if anything is unreadable, unexpected or missing. One writer at a time (locked)."""
import concurrent.futures, datetime, fcntl, glob, hashlib, json, os, pathlib, re, subprocess, sys, tempfile

SINCE = "2026-12-18"       # the first day after release 2's cutoff
HEAD = "# receipt SHA-256\trequest\tS3 LastModified\truns: first-last:block ID of first (scripts/receipt-heights.py)"
ROW = re.compile(r"[0-9a-f]{64}\t[0-9a-f]{64}\t20\d\d-\d\d-\d\dT[0-9:+]+\t\d{6,7}-\d{6,7}:[0-9a-f]{64}(,\d{6,7}-\d{6,7}:[0-9a-f]{64})*")


def sound(l):
    if not ROW.fullmatch(l): return False
    e = 0
    for x in l.split("\t")[3].split(","):
        a, z = map(int, x.split(":")[0].split("-"))
        if not e < a <= z < a + 144: return False
        e = z + 1
    return True


def aws(*a):
    return subprocess.run(["aws", "s3api", *a, "--output", "json"], check=True, capture_output=True, timeout=120).stdout


def unique(pairs):
    d = dict(pairs)
    if len(d) != len(pairs): raise ValueError("duplicate JSON key")
    return d


def runs(b):
    r = json.loads(b, object_pairs_hook=unique)
    if len(r["layers"]) != 1: raise ValueError("not a single-layer receipt")
    hs = r["layers"][0]["headers"]
    if not isinstance(hs, dict) or not hs or not all(
            re.fullmatch(r"[1-9]\d{5,6}", k) and re.fullmatch(r"[0-9a-f]{160}", v) for k, v in hs.items()):
        raise ValueError("headers are not height -> 80-byte header")
    h = {int(k): bytes.fromhex(v) for k, v in hs.items()}
    ident = {k: hashlib.sha256(hashlib.sha256(v).digest()).digest() for k, v in h.items()}
    out = []
    for k in sorted(h):
        if out and k == out[-1][1] + 1:
            if h[k][4:36] != ident[k - 1]: raise ValueError("header %d does not follow %d" % (k, k - 1))
            out[-1][1] = k
        else: out.append([k, k])
    return ",".join("%d-%d:%s" % (a, z, ident[a][::-1].hex()) for a, z in out)


def main(bucket, out, reports=None):
    out = pathlib.Path(out); out.parent.mkdir(parents=True, exist_ok=True)
    lock = open(str(out) + ".lock", "w"); fcntl.flock(lock, fcntl.LOCK_EX)
    old = out.read_text().splitlines() if out.exists() else [HEAD]
    if old[0] != HEAD or not all(map(sound, old[1:])): sys.exit("%s is damaged: not touched" % out)
    seen = {l.split("\t")[0]: l for l in old[1:]}
    if len(seen) != len(old) - 1: sys.exit("%s has a digest twice: not touched" % out)
    objs = json.loads(aws("list-objects-v2", "--bucket", bucket, "--prefix", "result/")).get("Contents", [])
    todo, bad, legacy = [], 0, 0
    for o in sorted(objs, key=lambda o: o["LastModified"]):
        m = re.fullmatch(r"result/([0-9a-f]{64})/([0-9a-f]{64})\.json", o["Key"])
        if m:
            todo.append((m.group(2), m.group(1), o["Key"], o["LastModified"]))
        elif re.fullmatch(r"result/[0-9a-f]{64}/receipt\.json", o["Key"]) and o["LastModified"] < "2026-11-23": legacy += 1
        else: bad += 1; print("BAD unexpected object %s" % o["Key"], file=sys.stderr)

    def one(t):
        digest, req, key, when = t
        try:
            with tempfile.TemporaryDirectory() as d:
                aws("get-object", "--bucket", bucket, "--key", key, d + "/r")
                b = open(d + "/r", "rb").read()
            if hashlib.sha256(b).hexdigest() != digest: raise ValueError("SHA-256 differs from its name")
            row = "\t".join((digest, req, when, runs(b)))
            if not sound(row): raise ValueError("row not in the expected form")
            if seen.get(digest, row) != row: raise ValueError("the kept row differs from the receipt")
            return row
        except Exception as e:
            print("BAD %s: %s: %s" % (key, type(e).__name__, e), file=sys.stderr)

    with concurrent.futures.ThreadPoolExecutor(6) as ex: got = list(ex.map(one, todo))
    bad += got.count(None); new = [x for x in got if x and x.split("\t")[0] not in seen]; rows = old + new
    if new:
        with tempfile.NamedTemporaryFile("w", dir=out.parent, delete=False) as f:
            f.write("\n".join(rows) + "\n"); f.flush(); os.fsync(f.fileno())
        os.replace(f.name, out)
    note = ""
    if reports:
        have = {l.split("\t")[1][:12] for l in rows[1:]}; done = set()
        day = datetime.date.fromisoformat(SINCE); now = datetime.datetime.now(datetime.timezone.utc)
        while day < now.date():                              # today's report may not be written yet
            p = "%s/%s.txt" % (reports, day); day += datetime.timedelta(1)
            if not os.path.exists(p): bad += 1; print("BAD no daily report %s" % p, file=sys.stderr)
        for p in glob.glob(reports + "/20??-??-??.txt"):
            for l in open(p):
                m = re.fullmatch(r"([0-9a-f]{12}) \S+ (\S+) COMPLETE\n?", l)
                if m and m.group(2) >= SINCE: done.add(m.group(1))
        miss = sorted(done - have); bad += len(miss); note = ", %d completed requests (by 12-character prefix) since %s all kept" % (len(done), SINCE)
        if miss: note = ", MISSING completed requests: %s" % " ".join(miss)
    print("receipt heights: %d new, %d kept, %d legacy skipped, %d bad%s" % (len(new), len(rows) - 1, legacy, bad, note))
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main(*sys.argv[1:]))
