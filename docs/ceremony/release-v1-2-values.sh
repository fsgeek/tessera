#!/usr/bin/env bash
# Fill the release 2 sheets from values computed at the source commit (PROTOCOL-ISSUES 8 and 9; Codex sheets r1 H5).
# The sheets in the repository carry named marks, <FILL: name> inline and <FILL-BLOCK: name> on a line of its own;
# this script computes every value from a fresh clone at the source commit and writes filled copies, so each value
# lands exactly where its name stands and nothing is copied by hand. The filled copies are what is printed.
#   bash docs/ceremony/release-v1-2-values.sh SOURCE_COMMIT SHEET_COMMIT MANUAL_FILE OUTDIR production
# (from r10, production only: the dry run is done, and only its source commit is accepted)
# The two sheets are read from git, at SHEET_COMMIT, in the same clone (Codex r3 N11): SHEET_COMMIT must be the
# source commit or a descendant of it on its first-parent line, so a sheet older than the source commit (a superseded
# ceremony) cannot be filled, and the bytes validated are the bytes filled (read once). No sheet path is accepted.
# Each sheet must also carry exactly the marks in REQ below and no literal 64-hex value (an already-filled or
# hand-edited sheet is refused; r2 N4). MANUAL_FILE: lines "name=value" for facts that are not computed (A14 commit,
# dry-run date, dry-run commit); each is validated; the production sheet needs all three. OUTDIR must not exist; the
# filled copies are written to a temporary directory and renamed to OUTDIR only when all succeeded (r2 N7). To check
# a printed sheet, fill again into a new OUTDIR and compare the files byte for byte (cmp). It checks the statement
# template's verifiable claims (the head is the parent of the commit that filled the template; the cutoff lies
# between them) and needs the network for `baseline` (the two Bitcoin explorers). REPO=<path or URL> overrides the
# clone source (default GitHub). Any failure exits nonzero and leaves no OUTDIR.
set -uo pipefail
export LC_ALL=C
REPO=${REPO:-https://github.com/fsgeek/tessera.git}
BASE=88c0b4ff4a60c338d261231550530e494b2fe05b          # release 1's source commit: release 2's diff baseline
die() { echo "FAILED: $*" >&2; exit 1; }
[ $# -eq 5 ] || { echo "usage: $0 SOURCE_COMMIT SHEET_COMMIT MANUAL_FILE OUTDIR production|dryrun" >&2; exit 2; }
S=$1; SC=$2; MAN=$(realpath "$3") || die "manual file"; OUTDIR=$4
case "$5" in production) K=PRODUCTION;; dryrun) die "the dry run is done (sheet r9, 2026-12-26); r10 fills production only";;
             *) die "the last argument is production";; esac
REHEARSED=2878d74abf398c9c2eaa97dd49e9e422f40725d4      # the dry run of 2026-12-26; a new rehearsal means a new value here
[ "$S" = "$REHEARSED" ] || die "the source commit is not the rehearsed one, $REHEARSED"
[[ $S =~ ^[0-9a-f]{40}$ ]] || die "SOURCE_COMMIT must be 40 lowercase hex"
[[ $SC =~ ^[0-9a-f]{40}$ ]] || die "SHEET_COMMIT must be 40 lowercase hex"
[ -f "$MAN" ] || die "no manual file $MAN (it may be empty)"
[ ! -e "$OUTDIR" ] || die "$OUTDIR exists"
PARENT=$(realpath "$(dirname "$OUTDIR")") && [ -d "$PARENT" ] || die "no parent directory for $OUTDIR"
OUTDIR=$PARENT/$(basename "$OUTDIR")
# Atomic output (Codex r2 N7): everything is written into a hidden temporary directory beside OUTDIR, which is
# renamed to OUTDIR only after every sheet is filled and written; a failure leaves no OUTDIR at all.
TMPO=$(mktemp -d "$PARENT/.fill.XXXXXX") && [ -d "$TMPO" ] || die "mktemp"
T=$(mktemp -d) && [ -d "$T" ] || die "mktemp"; trap 'rm -rf "$T" "$TMPO"' EXIT
git clone -q "$REPO" "$T/t" && cd "$T/t" && git checkout -q "$S" || die "clone or checkout"
[ "$(git rev-parse HEAD)" = "$S" ] || die "HEAD is not $S"
git cat-file -e "$SC^{commit}" || die "SHEET_COMMIT $SC is not in the repository"
fp=$(git rev-list --first-parent "$SC") || die "rev-list $SC"
grep -qx "$S" <<< "$fp" || die "SHEET_COMMIT is not the source commit or a first-parent descendant of it"
mkdir "$T/sheets" || die mkdir
SHEET=$T/sheets/release-v1-2-$K-SHEET.md
git show "$SC:docs/ceremony/release-v1-2-$K-SHEET.md" > "$SHEET" && [ -s "$SHEET" ] || die "no $K sheet at $SC"
RT=service/verifier/release/release_tool.py
python3 -I $RT build --repo . --commit HEAD --release 2 --out "$T/out" > "$T/build.txt" || die "build"
python3 -I $RT diff --repo . --base $BASE --commit HEAD --release 2 --out "$T/diff.txt" > "$T/diffline.txt" || die "diff"
python3 -I $RT check "$T/out/tessera-verifier-v1-2.parts" --repo . > "$T/check.txt" || die "check"
python3 -I $RT inspect "$T/out/tessera-verifier-v1-2.parts" > "$T/inspect.txt" || die "inspect"
python3 -I formal/freeze-v1/assemble.py --repo . --commit 270ca49 --out "$T/fz" > "$T/fz.txt" || die "assemble"
python3 -I $RT baseline --repo . --commit $BASE --source HEAD > "$T/bl.txt" || { cat "$T/bl.txt"; die "baseline (network)"; }
SHEET_COMMIT=$SC python3 -I - "$T" "$S" "$BASE" "$MAN" "$TMPO" "$SHEET" <<'EOF' || die "see above; nothing is to be printed"
import hashlib, os, re, subprocess, sys
T, S, BASE, MAN, OUT = sys.argv[1:6]; sheets = sys.argv[6:]; SC = os.environ["SHEET_COMMIT"]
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
    "BASELINE line": bl[0] if bl else "", "parts": m.group(1) if m else "", "sheet commit": SC,
}
# The `sources` check's expected counts, from the trust file itself. They were typed by hand until r7 and went stale
# when pins were added on 2026-12-17 (found by the biographer, 2026-12-20).
import json
tr = json.loads(rd("service/verifier/release/v1-2/trust.json"))
need(len(tr["root_ksks"]) == 2, "the sheets say 2 KSKs; the trust file has %d" % len(tr["root_ksks"]))
V["pin count"] = str(len(tr["header_pins"])); V["sources lines"] = str(len(tr["root_ksks"]) + len(tr["header_pins"]) + 1)
B = {"check": rd(T + "/check.txt").decode().rstrip("\n"), "freeze": rd(T + "/fz.txt").decode().rstrip("\n")}
# Manual facts, validated.
for line in rd(MAN).decode().splitlines():
    if not line.strip() or line.startswith("#"): continue
    k, _, v = line.partition("="); k, v = k.strip(), v.strip()
    need(k in ("A14 commit", "dry-run date", "dry-run commit"), "unknown manual name %r" % k)
    if k in ("A14 commit", "dry-run commit"):
        need(is_commit(v), "%s %r is not a commit in the repository" % (k, v))
    if k == "dry-run commit":
        need(v == S, "the dry-run commit is not the source commit: sheet r10 signs only what was rehearsed")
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
# The head must be exactly the commit before the one that filled the template (its first parent), and the cutoff
# must lie between the head's commit time and the filling commit's (Codex r2, M3): not an arbitrary ancestor.
filling = None
for c in git("rev-list", "--reverse", "--first-parent", S, "--", TPL).decode().split():
    try:
        if b"<FILL" not in show(c, TPL):
            filling = c; break
    except subprocess.CalledProcessError:
        pass
need(filling, "no commit on the source commit's first-parent history fills the template")
if filling:
    parent = git("rev-parse", filling + "^").decode().strip()
    need(head == parent, "repository head %r is not %s, the parent of the commit that filled the template" % (head, parent))
    ct = lambda c: int(git("show", "-s", "--format=%ct", c).decode())
    mc = re.search(r"^cutoff (\d{4}-\d\d-\d\dT\d\d:\d\d:\d\dZ)$", t, re.M)
    need(mc, "cutoff line")
    if mc:
        import calendar, time
        cut = calendar.timegm(time.strptime(mc.group(1), "%Y-%m-%dT%H:%M:%SZ"))
        need(ct(parent) <= cut <= ct(filling), "the cutoff is not between the head's commit time and the filling commit's")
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
        need(n and int(n.group(1)) == len([x for x in inv.splitlines() if x.strip() and not x.startswith(b"#")]), "inventory count")
    except subprocess.CalledProcessError:
        errs.append("no RECEIPT-INVENTORY.txt at the repository head")
need(after("release key, first leg: P-256, OpenPGP v4 fingerprint") == "CADC96CF002355F8E83FE97FAFF80961D825035E", "P-256 fingerprint")
if errs:
    print("\n".join("FAILED: " + e for e in errs)); sys.exit(1)
# The sheets to fill must be the pristine templates (Codex r2 N4): the kind is read from the title, every required
# mark must be present exactly as often as below (a mark replaced by a stale literal changes the count), and no
# 64-hex value may appear as a literal (an already-filled sheet has many). Changing a sheet's marks means changing
# this table in the same reviewed commit.
REQ = {
  "PRODUCTION": {"FILL-BLOCK: check": 1, "FILL-BLOCK: freeze": 1, "FILL: A14 commit": 1, "FILL: BASELINE line": 1,
                 "FILL: DIFF line": 2, "FILL: archive": 9, "FILL: change list": 2, "FILL: dry-run commit, groups": 2,
                 "FILL: dry-run date": 1, "FILL: first-accept.sh": 3, "FILL: parts": 1,
                 "FILL: reanchor-template.txt": 4, "FILL: release.pub.asc": 5, "FILL: release_tool.py": 6,
                 "FILL: sign-release.sh": 5, "FILL: source commit, groups": 1, "FILL: source commit": 3,
                 "FILL: template line": 1, "FILL: sheet commit": 2, "FILL: pin count": 2,
                 "FILL: sources lines": 1},
  "DRY RUN": {"FILL-BLOCK: check": 1, "FILL-BLOCK: freeze": 1, "FILL: BASELINE line": 1, "FILL: DIFF line": 2,
              "FILL: archive": 9, "FILL: change list": 2, "FILL: first-accept.sh": 3, "FILL: parts": 1,
              "FILL: reanchor-template.txt": 4, "FILL: release.pub.asc": 4, "FILL: release_tool.py": 6,
              "FILL: sign-release.sh": 5, "FILL: source commit, groups": 1, "FILL: source commit": 3,
              "FILL: template line": 1, "FILL: sheet commit": 2, "FILL: pin count": 2,
                 "FILL: sources lines": 1},
}
TITLE = {"PRODUCTION": "# PRODUCTION: verifier release 2", "DRY RUN": "# DRY RUN: verifier release 2"}
REVISION = "Sheet revision r10 (2026-12-27)."   # production; the dry-run sheet stays at r9, done, and is no longer filled
import collections
kinds = []
TEXT = {p: open(p, "rb").read().decode("utf-8") for p in sheets}    # read once; these exact bytes are filled
for p in sheets:
    s = TEXT[p]
    kind = [k for k, t in TITLE.items() if re.search("^" + re.escape(t), s, re.M)]
    if len(kind) != 1:
        errs.append("%s: not a release-2 sheet template (no PRODUCTION or DRY RUN title)" % p); continue
    kind = kind[0]; kinds.append(kind)
    if not re.search("^" + re.escape(REVISION) + "$", s, re.M):
        errs.append("%s: not sheet revision %r (a superseded or unreviewed sheet)" % (os.path.basename(p), REVISION))
    if re.search(r"\b[0-9a-f]{64}\b|[0-9a-f]{8}(?: [0-9a-f]{8}){7}", s):
        errs.append("%s: holds a literal 64-hex value: already filled, or a value typed in by hand" % p)
    got = collections.Counter(re.findall(r"<(FILL(?:-BLOCK)?: [^>]+)>", s))
    if got != collections.Counter(REQ[kind]):
        errs.append("%s: marks differ from the required set: missing %s, extra %s" % (os.path.basename(p),
            dict(collections.Counter(REQ[kind]) - got), dict(got - collections.Counter(REQ[kind]))))
    if kind == "PRODUCTION":
        for k in ("A14 commit", "dry-run date", "dry-run commit"):
            need(k in V, "the production sheet needs the manual fact %r" % k)
if len(set(kinds)) != len(kinds): errs.append("the same kind of sheet was given twice")
if errs:
    print("\n".join("FAILED: " + e for e in errs)); sys.exit(1)
# Fill each sheet.
done = []
for p in sheets:
    s = TEXT[p]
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
    with open(os.path.join(OUT, name), "x", encoding="utf-8") as f:
        f.write(filled); f.flush(); os.fsync(f.fileno())
    print("%s  %s" % (sha(filled.encode()), name))
print("source commit %s; every mark filled; the template's checkable claims hold." % S)
EOF
mv -T "$TMPO" "$OUTDIR" || die "could not rename the filled sheets into $OUTDIR"
chmod 755 "$OUTDIR"
echo "filled sheets in $OUTDIR"
