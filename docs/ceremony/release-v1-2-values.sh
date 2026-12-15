#!/usr/bin/env bash
# Fill the release 2 sheets from values computed at the source commit (PROTOCOL-ISSUES 8 and 9; Codex sheets r1 H5).
# The sheets in the repository carry named marks, <FILL: name> inline and <FILL-BLOCK: name> on a line of its own;
# this script computes every value from a fresh clone at the source commit and writes filled copies, so each value
# lands exactly where its name stands and nothing is copied by hand. The filled copies are what is printed.
#   bash docs/ceremony/release-v1-2-values.sh SOURCE_COMMIT MANUAL_FILE OUTDIR SHEET.md [SHEET.md ...]
# MANUAL_FILE: lines "name=value" for facts that are not computed (production only: A14 commit, dry-run date,
# dry-run commit); each is validated. OUTDIR must not exist. To check a printed sheet, fill again into a new OUTDIR
# and compare the files byte for byte (cmp). It also checks the statement template's verifiable claims against the
# repository (M3) and needs the network for `baseline` (the two Bitcoin explorers). REPO=<path or URL> overrides
# the clone source (default GitHub). Any failure exits nonzero and writes nothing usable.
set -uo pipefail
export LC_ALL=C
REPO=${REPO:-https://github.com/fsgeek/tessera.git}
BASE=88c0b4ff4a60c338d261231550530e494b2fe05b          # release 1's source commit: release 2's diff baseline
die() { echo "FAILED: $*" >&2; exit 1; }
[ $# -ge 4 ] || { echo "usage: $0 SOURCE_COMMIT MANUAL_FILE OUTDIR SHEET.md [SHEET.md ...]" >&2; exit 2; }
S=$1; MAN=$(realpath "$2") || die "manual file"; OUTDIR=$3; shift 3
[[ $S =~ ^[0-9a-f]{40}$ ]] || die "SOURCE_COMMIT must be 40 lowercase hex"
[ -f "$MAN" ] || die "no manual file $MAN (it may be empty)"
[ ! -e "$OUTDIR" ] || die "$OUTDIR exists"
SHEETS=(); for f in "$@"; do SHEETS+=("$(realpath "$f")") && [ -f "${SHEETS[-1]}" ] || die "no sheet $f"; done
mkdir -p "$OUTDIR" && OUTDIR=$(realpath "$OUTDIR") || die "mkdir $OUTDIR"
T=$(mktemp -d) && [ -d "$T" ] || die "mktemp"; trap 'rm -rf "$T"' EXIT
git clone -q "$REPO" "$T/t" && cd "$T/t" && git checkout -q "$S" || die "clone or checkout"
[ "$(git rev-parse HEAD)" = "$S" ] || die "HEAD is not $S"
RT=service/verifier/release/release_tool.py
python3 -I $RT build --repo . --commit HEAD --release 2 --out "$T/out" > "$T/build.txt" || die "build"
python3 -I $RT diff --repo . --base $BASE --commit HEAD --release 2 --out "$T/diff.txt" > "$T/diffline.txt" || die "diff"
python3 -I $RT check "$T/out/tessera-verifier-v1-2.parts" --repo . > "$T/check.txt" || die "check"
python3 -I $RT inspect "$T/out/tessera-verifier-v1-2.parts" > "$T/inspect.txt" || die "inspect"
python3 -I formal/freeze-v1/assemble.py --repo . --commit 270ca49 --out "$T/fz" > "$T/fz.txt" || die "assemble"
python3 -I $RT baseline --repo . --commit $BASE --source HEAD > "$T/bl.txt" || { cat "$T/bl.txt"; die "baseline (network)"; }
python3 -I - "$T" "$S" "$BASE" "$MAN" "$OUTDIR" "${SHEETS[@]}" <<'EOF' || die "see above; nothing is to be printed"
import hashlib, os, re, subprocess, sys
T, S, BASE, MAN, OUT = sys.argv[1:6]; sheets = sys.argv[6:]
def sha(b): return hashlib.sha256(b).hexdigest()
def g8(h): return " ".join(h[i:i + 8] for i in range(0, len(h), 8))
def rd(p): return open(p, "rb").read()
def git(*a): return subprocess.run(["git", "--no-replace-objects"] + list(a), check=True, capture_output=True).stdout
def show(c, p): return git("show", "%s:%s" % (c, p))
def is_commit(c): return re.fullmatch(r"[0-9a-f]{40}", c) and subprocess.run(["git", "cat-file", "-e", c + "^{commit}"]).returncode == 0
def ancestor(a, b): return subprocess.run(["git", "merge-base", "--is-ancestor", a, b]).returncode == 0
errs = []
def need(c, msg):
    if not c: errs.append(msg)
TPL = "docs/releases/v1-2/reanchor-template.txt"
arch = rd(T + "/out/tessera-verifier-v1-2.parts")
build = rd(T + "/build.txt").decode().strip()
need(build == "BUILT tessera-verifier-v1-2.parts  sha256 " + g8(sha(arch)), "build line")
diffline = rd(T + "/diffline.txt").decode().strip()
need(diffline.startswith("DIFF ") and "\n" not in diffline, "diff line")
bl = rd(T + "/bl.txt").decode().splitlines()
need(len(bl) == 2 and bl[0].startswith("BASELINE PASS: " + BASE), "baseline output")
m = re.fullmatch(r"INSPECT PASS: PRODUCTION release 2, (\d+) parts, R2 bindings hold\.", rd(T + "/inspect.txt").decode().splitlines()[0])
need(m, "inspect output")
tpl = rd(TPL)
V = {
    "source commit": S, "source commit, groups": g8(S), "archive": g8(sha(arch)),
    "release_tool.py": g8(sha(rd("service/verifier/release/release_tool.py"))),
    "sign-release.sh": g8(sha(rd("docs/ceremony/sign-release.sh"))),
    "first-accept.sh": g8(sha(rd("service/verifier/release/first-accept.sh"))),
    "reanchor-template.txt": g8(sha(tpl)),
    "release.pub.asc": g8(sha(rd("docs/ceremony/keys/release-CADC96CF002355F8E83FE97FAFF80961D825035E.pub.asc"))),
    "DIFF line": diffline, "change list": g8(sha(rd(T + "/diff.txt"))),
    "template line": "ASCII, %d lines, each of @KIND@ @SLH@ @NEXT@ exactly once" % tpl.count(b"\n"),
    "BASELINE line": bl[0] if bl else "", "parts": m.group(1) if m else "",
}
B = {"check": rd(T + "/check.txt").decode().rstrip("\n"), "freeze": rd(T + "/fz.txt").decode().rstrip("\n")}
# Manual facts, validated.
for line in rd(MAN).decode().splitlines():
    if not line.strip() or line.startswith("#"): continue
    k, _, v = line.partition("="); k, v = k.strip(), v.strip()
    need(k in ("A14 commit", "dry-run date", "dry-run commit"), "unknown manual name %r" % k)
    if k in ("A14 commit", "dry-run commit"):
        need(is_commit(v), "%s %r is not a commit in the repository" % (k, v))
    if k == "dry-run commit":
        need(ancestor(v, S), "the dry-run commit is not an ancestor of the source commit")
        V["dry-run commit, groups"] = g8(v)
    if k == "dry-run date":
        need(re.fullmatch(r"2026-12-\d\d|2027-01-\d\d", v), "dry-run date %r" % v)
    V[k] = v
# The statement template's verifiable claims (M3). Witness lines are not checkable here: the steward's evidence.
t = tpl.decode("ascii")
need("<FILL" not in t, "the template still has <FILL> marks: fill it and commit before fixing the source commit")
def after(label):
    i = t.find(label + "\n")
    return t[i + len(label) + 1:].split("\n", 1)[0].strip() if i >= 0 else None
head = after("repository head at the cutoff:")
need(head and is_commit(head) and head != S and ancestor(head, S), "repository head %r: a commit before the source commit" % head)
need(after("key assertion commit (window 2026-11-15T00:00:00Z to 2027-02-01T00:00:00Z):")
     == show(S, "docs/ceremony/assertion/git-stamp.txt").decode().strip(), "key assertion commit")
need(after("release 1 source commit:") == BASE, "release 1 source commit")
rec = show(S, "docs/releases/v1-1/published/record.txt").decode()
need(re.search(r"^%s  tessera-verifier-v1-1\.parts$" % re.escape(after("release 1 archive tessera-verifier-v1-1.parts, sha256:") or "x"), rec, re.M),
     "release 1 archive digest is not the one in docs/releases/v1-1/published/record.txt")
need(after("release 1 signature tessera-verifier-v1-1.parts.sig, sha256:")
     == sha(show(S, "docs/releases/v1-1/published/tessera-verifier-v1-1.parts.sig")), "release 1 signature digest")
if head and is_commit(head):
    need(after("release 1 bootstrap record docs/releases/v1-1/BOOTSTRAP-RECORD.md, sha256:")
         == sha(show(head, "docs/releases/v1-1/BOOTSTRAP-RECORD.md")), "release 1 bootstrap record digest at the head")
    try:
        inv = show(head, "docs/releases/v1-2/RECEIPT-INVENTORY.txt")
        need(after("receipt inventory docs/releases/v1-2/RECEIPT-INVENTORY.txt, sha256:") == sha(inv), "inventory digest")
        n = re.search(r"^  \((\d+) receipts", t, re.M)
        need(n and int(n.group(1)) == len([x for x in inv.splitlines() if x.strip()]), "inventory count")
    except subprocess.CalledProcessError:
        errs.append("no RECEIPT-INVENTORY.txt at the repository head")
need(after("release key, first leg: P-256, OpenPGP v4 fingerprint") == "CADC96CF002355F8E83FE97FAFF80961D825035E", "P-256 fingerprint")
if errs:
    print("\n".join("FAILED: " + e for e in errs)); sys.exit(1)
# Fill each sheet.
done = []
for p in sheets:
    s = open(p, encoding="utf-8").read()
    out = []
    for line in s.split("\n"):
        mb = re.fullmatch(r"<FILL-BLOCK: ([^>]+)>", line)
        if mb:
            if mb.group(1) not in B: errs.append("%s: unknown block %r" % (p, mb.group(1))); continue
            out.append(B[mb.group(1)]); continue
        def sub(mm):
            k = mm.group(1)
            if k not in V: errs.append("%s: no value for <FILL: %s>" % (os.path.basename(p), k)); return mm.group(0)
            return V[k]
        out.append(re.sub(r"<FILL: ([^>]+)>", sub, line))
    filled = "\n".join(out)
    if "<FILL" in filled: errs.append("%s: marks left after filling" % p)
    done.append((os.path.basename(p).replace(".md", ".filled.md"), filled))
if errs:
    print("\n".join("FAILED: " + e for e in errs)); sys.exit(1)
for name, filled in done:                       # written only when every sheet filled cleanly
    open(os.path.join(OUT, name), "x", encoding="utf-8").write(filled)
    print("%s  %s" % (sha(filled.encode()), name))
print("source commit %s; every mark filled; the template's checkable claims hold." % S)
EOF
