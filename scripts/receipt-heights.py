#!/usr/bin/env python3
"""Keep the Bitcoin block heights each new receipt depends on, before the service deletes the receipt.

The results bucket deletes a receipt 30 days after completion. Release 3 will pin the headers of every receipt after
release 2's cutoff, after some of them are gone, and pinning needs only the heights (release_tool.py pins --heights).
This keeps the heights and the receipt's digest, not the receipt. Append-only, read-only on AWS, safe to run again.
  receipt-heights.py BUCKET OUTFILE      (AWS_PROFILE selects the role)
Exit 1 if any receipt could not be read, checked against its digest name, or understood; nothing is recorded for it."""
import concurrent.futures, hashlib, json, os, pathlib, re, subprocess, sys, tempfile


def aws(*a):
    return subprocess.run(["aws", "s3api", *a, "--output", "json"], check=True, capture_output=True, timeout=120).stdout


def heights(receipt):
    hs = receipt["layers"][0]["headers"]                     # {"975705": "<160 hex: the 80-byte header>", ...}
    if not isinstance(hs, dict) or not hs or not all(
            re.fullmatch(r"9\d{5}|1\d{6}", k) and re.fullmatch(r"[0-9a-f]{160}", v) for k, v in hs.items()):
        raise ValueError("headers are not height -> 80-byte header")
    return sorted(map(int, hs))


def main(bucket, out):
    out = pathlib.Path(out)
    old = out.read_text().splitlines() if out.exists() else []
    seen = {l.split("\t")[0] for l in old if l and not l.startswith("#")}
    objs = json.loads(aws("list-objects-v2", "--bucket", bucket, "--prefix", "result/")).get("Contents", [])
    todo = []
    for o in sorted(objs, key=lambda o: o["LastModified"]):
        m = re.fullmatch(r"result/[0-9a-f]{64}/([0-9a-f]{64})\.json", o["Key"])
        if m and m.group(1) not in seen: todo.append((m.group(1), o["Key"], o["LastModified"]))

    def one(t):
        digest, key, when = t
        try:
            with tempfile.TemporaryDirectory() as d:
                aws("get-object", "--bucket", bucket, "--key", key, d + "/r")
                b = open(d + "/r", "rb").read()
            if hashlib.sha256(b).hexdigest() != digest: raise ValueError("SHA-256 differs from its name")
            return "%s\t%s\t%s" % (digest, when, ",".join(map(str, heights(json.loads(b)))))
        except Exception as e:
            print("BAD %s: %s: %s" % (key, type(e).__name__, e), file=sys.stderr)

    with concurrent.futures.ThreadPoolExecutor(6) as ex: got = list(ex.map(one, todo))
    new = [x for x in got if x]; bad = len(got) - len(new)
    if new or not out.exists():
        head = old or ["# receipt SHA-256\tcompleted (S3 LastModified)\tBitcoin block heights (scripts/receipt-heights.py)"]
        out.parent.mkdir(parents=True, exist_ok=True)
        tmp = out.with_name(out.name + ".new")
        with open(tmp, "w") as f: f.write("\n".join(head + new) + "\n"); f.flush(); os.fsync(f.fileno())
        os.replace(tmp, out)
    print("receipt heights: %d new, %d kept in all, %d bad" % (len(new), len(seen) + len(new), bad))
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main(*sys.argv[1:]))
