#!/usr/bin/env python3
"""Tessera V1 verifier release tool (profile section 15.9 R1-R5). Standard library only; Python 3.9 or later.
It runs on the NUC, on Tails (the author's sitting) and on a relying party's machine. It never signs.

  build     --repo R --commit C [--namespace PRODUCTION] [--release 1] --out DIR
            Assemble tessera-verifier-v1[-TEST]-<n>.parts from tracked blob bytes at commit C (R1), generate
            RELEASE.json (R2), check every R2 binding equality, print the archive SHA-256. Deterministic.
  diff      --repo R --base B --commit C [--release 1] --out FILE
            The author's reading copy: every file that enters the archive (plus the signing script and the release
            vectors) that was added or changed between the baseline commit B and C, in full, with each file's
            SHA-256 at C. The last line is the SHA-256 of everything above it; the printed copy carries the same line.
  baseline  --repo R --commit B --source C
            Networked (Tor on Tails): B's OpenTimestamps proof (timestamps/anchored/B.ots at C) against the block
            header from two explorers; prints the block height and its header time. Also: the freeze commit is an
            ancestor of B.
  check     ARCHIVE --repo R
            Archive grammar, R2 equalities, every part equal to its blob at the named source commit, the catalog and
            freeze record equal to the freeze commit's, then the authority entries to compare by eye.
  inspect   ARCHIVE
            Offline (the signing session): archive grammar and R2 equalities only; prints namespace, release, hash.
  sources   ARCHIVE
            Networked (Tor on Tails): KSK digests against IANA root-anchors.xml; header pins against two explorers.
  pins      --trust T --heights H1,H2,...
            Networked, preparation only: for each anchor height h, the headers h..h+5 from both explorers, byte-equal,
            each hashing to its block id, each linking to the one before; h+5 buried by PIN_DEPTH blocks. Adds the
            missing pins to the unsigned trust file T in place (an existing pin must equal the fetched hash, or it
            refuses); as_of is steward preparation policy (owner decision 2026-11-24): newest pinned header time, never below
            the previous as_of, never above the local clock (the profile only requires a valid nondecreasing horizon);
            one run at a time per trust file (flock), both outputs staged before either is replaced; version and
            previous_sha256 are untouched. Regenerates the release_constants.py beside T if present.
  verify-sig ARCHIVE SIG --fingerprint F --key KEY [--gpgv P]
            R3 signature check alone: one unarmored rule-O signature, the key file is exactly the key F, then gpgv
            with a keyring holding only that key. Says nothing about the namespace.
  acquire   ARCHIVE SIG --fingerprint F --key KEY --slh-sig S --slh-key K --slh-fingerprint SF
            [--namespace PRODUCTION|TEST] [--out DIR] [--gpgv P] [--openssl P]
            Release 2 and later (A14): both signatures (R3 P-256 and R3a SLH-DSA-SHA2-256s) must verify over the
            same bytes, read once, before anything else; any failure is RELEASE_SIG; release 1 is refused here.
            Reads ARCHIVE and SIG once into a private directory and uses only that copy: verify-sig, R2 equalities,
            the expected namespace (PRODUCTION unless TEST is named). Without --out it stops there. With --out it
            unpacks into the new directory DIR and runs DIR/service/verifier/install.sh on it.
  bindings  ROOT
            install.sh's check on an unpacked release: the tree holds exactly the manifest's files, and R2 holds;
            prints the release_constants.py path to install.

F is the release key's full fingerprint as the relying party obtained it out of band (R5): never from the release.
"""
import argparse
import ast
import base64
import calendar
import difflib
import hashlib
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
import time

FREEZE_COMMIT = "52ee17918c5ed841587d78cb2ca3e8c54c4682d2"   # the author's freeze-record commit (OTS-anchored)
FREEZE_RECORD = "formal/freeze-v1/FREEZE-RECORD.md"
FREEZE_RECORD_SHA256 = "05542967b091424a614afd38a32cfb847b9b6b3f0e5a7b7103b11cd22d95575e"
FROZEN_CATALOG = "formal/freeze-v1/objects/catalog.json"
FROZEN_CATALOG_SHA256 = "aaf4306fed070119022c8486219f5160dc869edaa929f323d962fbb679e27fc2"
V = "service/verifier/"
SHA1DC = V + "vendor/sha1collisiondetection/"
FILES = ["docs/V1-RELYING-PARTY.md", FROZEN_CATALOG, V + "README.md", V + "install.sh", V + "requirements.lock",
         V + "release/release_tool.py",
         "docs/release-2-FIRST-ACCEPTANCE.md", V + "release/first-accept.sh"]   # release 2: shipped for later reference;
#   a first acceptance must use a copy obtained and read apart from the archive (A14.2(2)), never this one.
DIRS = [V + "tessera_verify/", V + "vendor/"]
EXCLUDE = {V + "tessera_verify/release_constants.py"}          # the source tree's unprovisioned copy
REQUIRED = FILES + [V + "vendor/SHA1DC-PIN.md", V + "tessera_verify/__init__.py", V + "tessera_verify/cli.py",
                    V + "tessera_verify/verify.py"] + [SHA1DC + p for p in (
                        "lib/sha1.c", "lib/sha1.h", "lib/ubc_check.c", "lib/ubc_check.h", "src/main.c", "Makefile",
                        "test/shattered-1.pdf")]               # R1's required parts; install.sh needs every one
READ_ALSO = ["docs/ceremony/sign-release.sh"]                   # run in the signing session; not in the archive
READ_ALSO_DIRS = ["service/release-vectors/"]
MANIFEST_KEYS = {"format", "namespace", "release", "profile", "source_commit", "trust_config_sha256",
                 "trust_config_version", "catalog_sha256", "freeze_record_sha256", "parts", "release_key_successor"}
CONSTANT_NAMES = ["NAMESPACE", "TRUST_SHA256", "CATALOG_SHA256", "CATALOG_BYTES", "UNICODE_VERSION"]
HEADER = re.compile(rb"tessera-v1-part ([A-Za-z0-9._/-]+) (0|[1-9][0-9]*)\n")
HEX64, DEC = re.compile(r"[0-9a-f]{64}"), re.compile(r"0|[1-9][0-9]*")
N = 0xFFFFFFFF00000000FFFFFFFFFFFFFFFFBCE6FAADA7179E84F3B9CAC2FC632551   # P-256 group order
P256_OID = bytes.fromhex("2a8648ce3d030107")
EXPLORERS = ("https://blockstream.info/api", "https://mempool.space/api")


class Refused(Exception):
    pass


def need(cond, why):
    if not cond:
        raise Refused(why)


def sha(b):
    return hashlib.sha256(b).hexdigest()


def load_json(raw, what):
    try:
        return json.loads(raw.decode("utf-8"))
    except ValueError:
        raise Refused(what + " is not JSON") from None


def jcs(obj):  # RFC 8785 for this manifest: ASCII strings, null and objects only, no numbers
    out = json.dumps(obj, sort_keys=True, separators=(",", ":"), ensure_ascii=True)
    need(out.isascii(), "manifest is not ASCII")
    return out.encode()


def stem(namespace, n):
    return "tessera-verifier-v1-%s%s" % ("TEST-" if namespace == "TEST" else "", n)


def release_dir(namespace, n):
    return V + "release/v1-%s%s/" % ("TEST-" if namespace == "TEST" else "", n)


def git(repo, *args):
    # --no-replace-objects: a local replace ref must not change what a commit resolves to (review L1).
    return subprocess.run(["git", "--no-replace-objects", "-C", repo] + list(args), check=True,
                          capture_output=True).stdout


def blobs_at(repo, commit):
    """{path: blob id} of tracked regular files at commit: no working tree, no newline conversion, no symlinks."""
    out = {}
    for rec in git(repo, "ls-tree", "-r", "-z", "--full-tree", commit).split(b"\0"):
        if not rec:
            continue
        meta, path = rec.split(b"\t", 1)
        mode, kind, oid = meta.split(b" ")
        if kind == b"blob" and mode in (b"100644", b"100755"):
            out[path.decode()] = oid.decode()
    return out


def read_blob(repo, oid):
    return git(repo, "cat-file", "blob", oid)


def resolve(repo, commit):
    return git(repo, "rev-parse", "--verify", commit + "^{commit}").decode().strip()


def archive_paths(tree, namespace, n):
    d = release_dir(namespace, n)
    want = set(FILES) | {d + "trust.json", d + "release_constants.py"}
    return want | ({p for p in tree if any(p.startswith(x) for x in DIRS)} - EXCLUDE)


# ---- section 15.8 part format ----

def assemble(parts):
    out = bytearray()
    for path in sorted(parts):
        out += b"tessera-v1-part %s %d\n" % (path.encode(), len(parts[path])) + parts[path] + b"\n"
    return bytes(out)


def parse_archive(data):
    parts, pos, last = {}, 0, None
    while pos < len(data):
        m = HEADER.match(data, pos)
        need(m, "bad part header at byte %d" % pos)
        path, n = m.group(1).decode(), int(m.group(2))
        need(not path.startswith("/") and all(c not in ("", ".", "..") for c in path.split("/")), "bad path " + path)
        need(last is None or path > last, "paths not strictly sorted at " + path)
        start = m.end()
        need(start + n < len(data) + 1 and data[start + n:start + n + 1] == b"\n", "bad part length " + path)
        parts[path], pos, last = data[start:start + n], start + n + 1, path
    need(parts, "empty archive")
    return parts


# ---- R2: manifest, constants, binding equalities ----

def constants_source(namespace, trust, catalog):
    return ('"""Release bindings (profile 15.9 R2), generated for one release; installed by install.sh as\n'
            'tessera_verify/release_constants.py. Machine-independent facts only."""\n'
            "NAMESPACE = %r\nTRUST_SHA256 = %r\nCATALOG_SHA256 = %r\nCATALOG_BYTES = %r\nUNICODE_VERSION = '16.0.0'\n"
            % (namespace, sha(trust), sha(catalog), catalog)).encode()


def parse_constants(src):
    """Read the five assignments without executing anything."""
    tree = ast.parse(src.decode("ascii"))
    body = tree.body[1:] if tree.body and isinstance(tree.body[0], ast.Expr) and isinstance(tree.body[0].value, ast.Constant) else tree.body
    got = {}
    for node in body:
        need(isinstance(node, ast.Assign) and len(node.targets) == 1 and isinstance(node.targets[0], ast.Name),
             "release_constants.py holds something other than assignments")
        got[node.targets[0].id] = ast.literal_eval(node.value)
    need(list(got) == CONSTANT_NAMES, "release_constants.py names %s" % list(got))
    return got


def check_bindings(parts):
    """Every R2 binding equality and R1's required parts. Returns (manifest, trust object, constants path)."""
    need("RELEASE.json" in parts, "no RELEASE.json")
    raw = parts["RELEASE.json"]
    m = load_json(raw, "RELEASE.json")
    need(isinstance(m, dict) and set(m) == MANIFEST_KEYS and jcs(m) == raw, "RELEASE.json is not the closed JCS object")
    for k in MANIFEST_KEYS - {"parts", "release_key_successor"}:
        need(isinstance(m[k], str), "RELEASE.json %s is not a string" % k)
    need(m["format"] == "tessera-v1-release/1" and m["profile"] == "tessera-v1-strict", "format or profile")
    need(m["namespace"] in ("PRODUCTION", "TEST"), "namespace")
    need(DEC.fullmatch(m["release"]) and m["release"] != "0", "release number")
    need(DEC.fullmatch(m["trust_config_version"]) and m["trust_config_version"] != "0", "trust_config_version")
    need(re.fullmatch(r"[0-9a-f]{40}", m["source_commit"]), "source_commit")
    for k in ("trust_config_sha256", "catalog_sha256", "freeze_record_sha256"):
        need(HEX64.fullmatch(m[k]), k)
    s = m["release_key_successor"]
    need(s is None or (isinstance(s, str) and re.fullmatch(r"[0-9A-F]{40}", s)), "release_key_successor")
    others = {p: b for p, b in parts.items() if p != "RELEASE.json"}
    need(isinstance(m["parts"], dict) and set(m["parts"]) == set(others), "parts paths differ from the archive's")
    for p, b in others.items():
        need(isinstance(m["parts"][p], str) and m["parts"][p] == sha(b), "part hash differs: " + p)
    d = release_dir(m["namespace"], m["release"])
    tpath, cpath = d + "trust.json", d + "release_constants.py"
    missing = sorted(set(REQUIRED + [tpath, cpath]) - set(others))
    need(not missing, "a required part is missing: %s" % missing)
    trust, catalog = others[tpath], others[FROZEN_CATALOG]
    c = parse_constants(others[cpath])
    need(sha(trust) == m["trust_config_sha256"] == c["TRUST_SHA256"], "trust hash binding")
    need(sha(catalog) == m["catalog_sha256"] == c["CATALOG_SHA256"] and c["CATALOG_BYTES"] == catalog, "catalog binding")
    t = load_json(trust, "trust.json")
    need(isinstance(t, dict) and t.get("version") == m["trust_config_version"], "trust version binding")
    need(t.get("format") == "tessera-v1-trust/1" and t.get("profile") == "tessera-v1-strict", "trust.json format or profile")
    if m["release"] == "1":   # no earlier release: the chain starts here (profile section 5)
        need(t["version"] == "1" and t.get("previous_sha256") == "0" * 64, "release 1 must carry trust version 1, previous 64 zeros")
    need(c["NAMESPACE"] == m["namespace"] and c["UNICODE_VERSION"] == "16.0.0", "namespace binding")
    if m["namespace"] == "PRODUCTION":
        need(m["freeze_record_sha256"] == FREEZE_RECORD_SHA256 and m["catalog_sha256"] == FROZEN_CATALOG_SHA256,
             "PRODUCTION catalog is not the freeze record's")
    return m, t, cpath


# ---- build ----

def build(repo, commit, namespace, n):
    commit = resolve(repo, commit)
    tree = blobs_at(repo, commit)
    d = release_dir(namespace, n)
    want = archive_paths(tree, namespace, n)
    missing = sorted(want - set(tree))
    need(not missing, "not tracked at %s: %s" % (commit, missing))
    parts = {p: read_blob(repo, tree[p]) for p in want}
    freeze = blobs_at(repo, FREEZE_COMMIT)
    record = read_blob(repo, freeze[FREEZE_RECORD])
    need(parts[FROZEN_CATALOG] == read_blob(repo, freeze[FROZEN_CATALOG]), "catalog differs from the freeze commit's")
    trust = parts[d + "trust.json"]
    manifest = {"format": "tessera-v1-release/1", "namespace": namespace, "release": str(n),
                "profile": "tessera-v1-strict", "source_commit": commit, "trust_config_sha256": sha(trust),
                "trust_config_version": json.loads(trust)["version"], "catalog_sha256": sha(parts[FROZEN_CATALOG]),
                "freeze_record_sha256": sha(record), "parts": {p: sha(b) for p, b in parts.items()},
                "release_key_successor": None}
    parts["RELEASE.json"] = jcs(manifest)
    check_bindings(parts)
    return stem(namespace, n) + ".parts", assemble(parts)


# ---- the author's reading copy and baseline ----

def diff(repo, base, commit, n):
    """Text of every archive file (and READ_ALSO file) added or changed from base to commit; last line its hash."""
    base, commit = resolve(repo, base), resolve(repo, commit)
    new, old = blobs_at(repo, commit), blobs_at(repo, base)
    paths = archive_paths(new, "PRODUCTION", n) | set(READ_ALSO)
    paths |= {p for p in new if any(p.startswith(x) for x in READ_ALSO_DIRS)}
    missing = sorted(paths - set(new))
    need(not missing, "not tracked at %s: %s" % (commit, missing))
    gone = sorted(p for p in old if p not in paths and (p in FILES or p in READ_ALSO or
                  any(p.startswith(x) for x in DIRS + READ_ALSO_DIRS)) and p not in EXCLUDE)
    out = ["Tessera verifier release %s: the files that differ from the baseline" % n,
           "baseline commit %s" % base, "source commit   %s" % commit,
           "Every file below enters the archive except docs/ceremony/sign-release.sh and service/release-vectors/,",
           "which run in the signing session. RELEASE.json is generated by the build and is not listed.", ""]
    changed = []
    for p in sorted(paths):
        b = read_blob(repo, new[p])
        a = read_blob(repo, old[p]) if p in old else None
        status = "unchanged" if a == b else ("changed" if a is not None else "added")
        out.append("%-9s %s  %s" % (status, sha(b), p))
        if a != b:
            changed.append((p, a, b))
    for p in gone:
        out.append("removed   %s  %s" % (" " * 64, p))
    for p, a, b in changed:
        out += ["", "=" * 100, "%s  (%s, %d bytes, sha256 %s)" % (p, "added" if a is None else "changed", len(b), sha(b)),
                "=" * 100]
        if b"\0" in b or (a is not None and b"\0" in a):
            out.append("(binary)")
            continue
        try:
            new_t, old_t = b.decode("utf-8"), (a or b"").decode("utf-8")
        except UnicodeDecodeError:
            out.append("(not UTF-8)")
            continue
        if a is None and p.endswith(".json"):          # one-line JSON, shown indented for reading
            out += ["(the file is one line; shown indented, keys in file order)"] + json.dumps(
                json.loads(new_t), indent=1, ensure_ascii=False).splitlines()
        elif a is None:
            out += new_t.splitlines()
        else:
            out += [l.rstrip("\n") for l in difflib.unified_diff(old_t.splitlines(), new_t.splitlines(),
                                                                  "baseline", "source", n=3, lineterm="")]
    body = ("\n".join(out) + "\n").encode("utf-8")
    line = "DIFF %d added or changed, %d removed; sha256 of the text above %s" % (len(changed), len(gone), groups(sha(body), 8))
    return body + (line + "\n").encode(), line


def ots_heights(raw, digest):
    """Bitcoin attestations [(height, merkle root)] of an OTS proof in the profile section 15.2 grammar over digest."""
    magic = bytes.fromhex("004f70656e54696d657374616d7073000050726f6f6600bf89e2e884e89294")
    pos = [0]

    def take(k):
        need(pos[0] + k <= len(raw), "OTS proof truncated")
        pos[0] += k
        return raw[pos[0] - k:pos[0]]

    def varuint():
        v = 0
        for i in range(5):
            b = take(1)[0]
            v |= (b & 0x7F) << (7 * i)
            if not b & 0x80:
                need(v <= 0xFFFFFFFF and (i == 0 or b), "OTS varuint")
                return v
        raise Refused("OTS varuint")

    need(take(len(magic)) == magic and varuint() == 1 and take(1) == b"\x08", "not an OTS proof")
    need(take(32) == digest, "the OTS proof is not over this file")
    found, stack = [], [(digest, 0)]
    while stack:                                       # the prototype's iterative walk (prototype/e2e/otsutil.py)
        msg, depth = stack.pop()
        need(depth <= 256, "OTS depth")
        if raw[pos[0]:pos[0] + 1] == b"\xff":            # fork: this node continues after the branch that follows
            take(1)
            stack.append((msg, depth))
        op = take(1)[0]
        if op == 0x00:
            tag, payload = take(8), take(varuint())
            if tag == bytes.fromhex("0588960d73d71901"):
                v, i = 0, 0
                for i, b in enumerate(payload):
                    v |= (b & 0x7F) << (7 * i)
                    if not b & 0x80:
                        break
                need(payload and i == len(payload) - 1 and len(msg) == 32, "OTS bitcoin attestation")
                found.append((v, msg))
        elif op in (0x08, 0xF0, 0xF1):
            arg = b"" if op == 0x08 else take(varuint())
            need(op == 0x08 or 1 <= len(arg) <= 4096, "OTS operation argument")
            stack.append((hashlib.sha256(msg).digest() if op == 0x08 else (msg + arg if op == 0xF0 else arg + msg), depth + 1))
        else:
            raise Refused("OTS operation %#x outside the profile grammar" % op)
    need(pos[0] == len(raw), "trailing bytes in the OTS proof")
    return found


def baseline(repo, commit, source):
    """The proof is committed after the commit it stamps, so it is read from the source commit's tree."""
    commit, source = resolve(repo, commit), resolve(repo, source)
    tree = blobs_at(repo, source)
    stamp, proof = "timestamps/anchored/" + commit, "timestamps/anchored/" + commit + ".ots"
    need(stamp in tree and proof in tree, "no anchored OpenTimestamps proof for %s at %s" % (commit, source))
    data = read_blob(repo, tree[stamp])
    need(data == (commit + "\n").encode(), "the stamped file is not the commit id")
    atts = ots_heights(read_blob(repo, tree[proof]), hashlib.sha256(data).digest())
    need(atts, "the proof has no Bitcoin attestation (pending only)")
    height, root = min(atts)
    headers = []
    for api in EXPLORERS:
        bh = fetch("%s/block-height/%d" % (api, height))
        hdr = bytes.fromhex(fetch("%s/block/%s/header" % (api, bh)))
        need(len(hdr) == 80 and hashlib.sha256(hashlib.sha256(hdr).digest()).digest()[::-1].hex() == bh,
             "%s: header does not hash to its block id" % api)
        headers.append(hdr)
    need(headers[0] == headers[1], "the two explorers disagree on block %d" % height)
    need(headers[0][36:68] == root, "the proof's merkle root is not block %d's" % height)
    git(repo, "merge-base", "--is-ancestor", FREEZE_COMMIT, commit)
    t = time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime(int.from_bytes(headers[0][68:72], "little")))
    print("BASELINE PASS: %s existed by Bitcoin block %d, header time %s (blockstream.info and mempool.space agree);"
          % (commit, height, t))
    print("  freeze commit %s is its ancestor." % FREEZE_COMMIT)


# ---- the author's check ----

def v4_fingerprint(body):
    return hashlib.sha1(b"\x99" + len(body).to_bytes(2, "big") + body).hexdigest().upper()


def groups(h, k=4):
    return " ".join(h[i:i + k] for i in range(0, len(h), k))


def check(archive_path, repo):
    data = open(archive_path, "rb").read()
    parts = parse_archive(data)
    m, t, cpath = check_bindings(parts)
    tree = blobs_at(repo, m["source_commit"])
    for p, b in parts.items():
        if p != "RELEASE.json":
            need(p in tree and read_blob(repo, tree[p]) == b, "part differs from its blob at the source commit: " + p)
    freeze = blobs_at(repo, FREEZE_COMMIT)
    record = read_blob(repo, freeze[FREEZE_RECORD])
    need(sha(record) == m["freeze_record_sha256"], "freeze record hash")
    need(("`catalog.json` | 662 | `%s`" % m["catalog_sha256"]).encode() in record, "catalog hash not in the freeze record")
    need(parts[FROZEN_CATALOG] == read_blob(repo, freeze[FROZEN_CATALOG]), "catalog differs from the freeze commit's")
    print("CHECK PASS: grammar, R2 bindings, every part equals its blob at the source commit, catalog = freeze record.")
    print("  archive        %s  sha256 %s" % (os.path.basename(archive_path), groups(sha(data), 8)))
    print("  namespace      %s   release %s   successor %s" % (m["namespace"], m["release"], m["release_key_successor"]))
    print("  source commit  %s" % m["source_commit"])
    print("  freeze commit  %s   record sha256 %s" % (FREEZE_COMMIT, groups(m["freeze_record_sha256"], 8)))
    print("  catalog        sha256 %s" % groups(m["catalog_sha256"], 8))
    print("  trust file     sha256 %s   version %s   as_of %s" % (groups(m["trust_config_sha256"], 8), t["version"], t["as_of"]))
    print("  parts          %d" % len(parts))
    for k in t["repository_keys"]:
        print("  repository key %s  from %s to %s" % (groups(v4_fingerprint(base64.b64decode(k["key"]))),
                                                   k["signing_start"], k["signing_end"]))
    for k in t["root_ksks"]:
        print("  root KSK       %s tag %s DS %s" % (k["name"], k["key_tag"], groups(k["ds_sha256"], 8)))
    hs = sorted(int(h) for h in t["header_pins"])
    runs = []                                  # consecutive heights, one run per line (PROTOCOL-ISSUES item 15)
    for h in hs:
        if runs and h == runs[-1][-1] + 1:
            runs[-1].append(h)
        else:
            runs.append([h])
    print("  header pins    %d heights in %d runs, one run per line:" % (len(hs), len(runs)))
    for r in runs:
        print("    " + " ".join(str(h) for h in r))


def fetch(url):
    """Through Tails' Tor SOCKS port when present; curl is used because urllib has no SOCKS support."""
    args = ["curl", "-fsS", "--max-time", "60", "-A", "tessera-release-check"]
    if os.path.exists("/etc/amnesia"):
        args += ["--socks5-hostname", "127.0.0.1:9050"]
    return subprocess.run(args + [url], check=True, capture_output=True).stdout.decode().strip()


def sources(archive_path):
    m, t, _ = check_bindings(parse_archive(open(archive_path, "rb").read()))
    xml = fetch("https://data.iana.org/root-anchors/root-anchors.xml")
    for k in t["root_ksks"]:
        hit = re.search(r"<KeyTag>%s</KeyTag>\s*<Algorithm>%s</Algorithm>\s*<DigestType>2</DigestType>\s*<Digest>%s</Digest>"
                        % (k["key_tag"], k["algorithm"], k["ds_sha256"].upper()), xml)
        need(hit, "IANA root-anchors.xml does not list %s tag %s with this digest" % (k["name"], k["key_tag"]))
        print("  %s tag %s: digest equals IANA root-anchors.xml" % (k["name"], k["key_tag"]))
    for h, pin in sorted(t["header_pins"].items(), key=lambda x: int(x[0])):
        got = [fetch("%s/block-height/%s" % (api, h)) for api in EXPLORERS]
        need(got[0] == got[1] == pin, "pin %s: blockstream %s, mempool %s" % (h, got[0], got[1]))
        print("  height %s: pin equals blockstream.info and mempool.space" % h)
    print("SOURCES PASS: %d KSKs and %d pins equal their public sources." % (len(t["root_ksks"]), len(t["header_pins"])))


# ---- header pins (profile sections 5 and 7.2; preparation, before the author's sitting) ----

PIN_DEPTH = 6   # owner choice: h+5 (the profile's k = 6 needs only that it exists) has 6 confirmations, so a pin is
                # not taken from the tip; pins are immutable (profile section 5), a reorged pin could never be fixed


def utc_s(s):
    need(re.fullmatch(r"\d{4}-\d\d-\d\dT\d\d:\d\d:\d\dZ", s), "as_of grammar")
    return calendar.timegm(time.strptime(s, "%Y-%m-%dT%H:%M:%SZ"))


def run_headers(h, get=None):
    """Headers h..h+5 as {height: (block id, 80 bytes)}: both explorers byte-equal, hashes and links checked."""
    get = get or fetch
    tips = [int(get("%s/blocks/tip/height" % api)) for api in EXPLORERS]
    need(min(tips) >= h + 5 + PIN_DEPTH - 1, "height %d: h+5 = %d has fewer than %d confirmations (tips %s)"
         % (h, h + 5, PIN_DEPTH, tips))
    out = {}
    for j in range(h, h + 6):
        got = []
        for api in EXPLORERS:
            bh = get("%s/block-height/%d" % (api, j))
            hdr = bytes.fromhex(get("%s/block/%s/header" % (api, bh)))
            need(len(hdr) == 80 and hashlib.sha256(hashlib.sha256(hdr).digest()).digest()[::-1].hex() == bh,
                 "%s: header %d does not hash to its block id" % (api, j))
            got.append((bh, hdr))
        need(got[0] == got[1], "the two explorers disagree on block %d" % j)
        if j > h:
            need(got[0][1][4:36] == hashlib.sha256(hashlib.sha256(out[j - 1][1]).digest()).digest(),
                 "block %d does not link to block %d" % (j, j - 1))
        out[j] = got[0]
    return out


def add_pins(trust_raw, heights, get=None, now=None):
    """-> (new trust bytes, added heights, as_of). Refuses on any disagreement; never alters an existing pin."""
    t = load_json(trust_raw, "trust file")
    need(jcs(t) == trust_raw, "the trust file is not in its canonical form")
    need(heights and len(set(heights)) == len(heights), "heights must be nonempty and distinct")
    keys = list(t["header_pins"])
    need(all(re.fullmatch(r"[1-9][0-9]*", k) for k in keys) and len({int(k) for k in keys}) == len(keys),
         "header_pins keys must be canonical decimal heights (no leading zeros, no duplicates)")
    pins, added, latest = dict(t["header_pins"]), [], utc_s(t["as_of"])
    for h in sorted(heights):
        need(0 < h < 10 ** 7, "height %d" % h)
        for j, (bh, hdr) in sorted(run_headers(h, get).items()):
            if str(j) in pins:
                need(pins[str(j)] == bh, "height %d is pinned to %s; both explorers say %s" % (j, pins[str(j)], bh))
            else:
                pins[str(j)] = bh
                added.append(j)
            latest = max(latest, int.from_bytes(hdr[68:72], "little"))
    need(latest <= (now if now is not None else time.time()), "a header time is later than this machine's clock")
    as_of = time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime(latest))
    new = dict(t, header_pins=pins, as_of=as_of)
    need(new["version"] == t["version"] and new["previous_sha256"] == t["previous_sha256"], "version or previous")
    return jcs(new), added, as_of


def pins_cmd(trust_path, heights):
    """Serialized per trust file (flock); both outputs staged in unique temp files before either is replaced."""
    import fcntl
    d = os.path.dirname(os.path.abspath(trust_path))
    lock_path = os.path.abspath(trust_path) + ".lock"
    while True:   # the lock file is removed at the end, so confirm the locked file is still the one at the path
        lock = open(lock_path, "a")
        fcntl.flock(lock, fcntl.LOCK_EX)
        try:
            same = os.stat(lock_path).st_ino == os.fstat(lock.fileno()).st_ino
        except FileNotFoundError:
            same = False
        if same:
            break
        lock.close()
    staged = []
    try:
        raw = open(trust_path, "rb").read()
        new, added, as_of = add_pins(raw, heights)
        cpath = os.path.join(d, "release_constants.py")
        c = parse_constants(open(cpath, "rb").read()) if os.path.exists(cpath) else None
        outs = [(os.path.abspath(trust_path), new)]
        if c:
            outs.append((cpath, constants_source(c["NAMESPACE"], new, c["CATALOG_BYTES"])))
        for path, data in outs:
            fd, tmp = tempfile.mkstemp(dir=d, prefix=os.path.basename(path) + ".", suffix=".new")
            staged.append((path, tmp))
            with os.fdopen(fd, "wb") as fh:
                fh.write(data)
        need(open(trust_path, "rb").read() == raw, "the trust file changed during this run; nothing was written")
        os.replace(staged[0][1], staged[0][0])
        if len(staged) > 1:
            try:
                os.replace(staged[1][1], staged[1][0])
            except BaseException:
                fd, back = tempfile.mkstemp(dir=d, prefix="trust.json.", suffix=".new")
                staged.append((None, back))
                with os.fdopen(fd, "wb") as fh:
                    fh.write(raw)
                os.replace(back, staged[0][0])
                raise
    finally:
        for _, tmp in staged:
            try:
                os.unlink(tmp)
            except FileNotFoundError:
                pass
        try:
            os.unlink(lock_path)
        except FileNotFoundError:
            pass
        lock.close()
    t = json.loads(new)
    print("PINS ADDED %d: %s" % (len(added), " ".join(str(h) for h in added) or "(none)"))
    print("  %d pins; as_of %s; trust sha256 %s%s" % (len(t["header_pins"]), as_of, groups(sha(new), 8),
                                                     "; release_constants.py regenerated" if c else ""))


# ---- R3: rule-O signature and the release key ----

def dearmor(raw):
    if not raw.startswith(b"-----BEGIN PGP PUBLIC KEY BLOCK-----"):
        return raw
    lines = raw.decode("ascii").splitlines()
    end = lines.index("-----END PGP PUBLIC KEY BLOCK-----")
    body = lines[1:end]
    body = body[body.index("") + 1:]                       # skip armor headers up to the blank line
    return base64.b64decode("".join(l for l in body if not l.startswith("=")), validate=True)


def packets(data):
    out, pos = [], 0
    while pos < len(data):
        b = data[pos]
        need(b & 0x80, "not an OpenPGP packet")
        if b & 0x40:                                        # new format
            tag, o = b & 0x3F, data[pos + 1]
            if o < 192:
                n, h = o, 2
            elif o < 224:
                n, h = ((o - 192) << 8) + data[pos + 2] + 192, 3
            else:
                need(o == 255, "partial lengths are not allowed")
                n, h = int.from_bytes(data[pos + 2:pos + 6], "big"), 6
        else:
            tag, lt = (b >> 2) & 0x0F, b & 3
            need(lt != 3, "indeterminate length")
            k = 1 << lt
            n, h = int.from_bytes(data[pos + 1:pos + 1 + k], "big"), 1 + k
        need(pos + h + n <= len(data), "truncated packet")
        out.append((tag, data[pos + h:pos + h + n]))
        pos += h + n
    return out


def release_key(path, fingerprint):
    """The key file must hold exactly one v4 ECDSA P-256 primary key, no subkeys, whose fingerprint is F."""
    raw = dearmor(open(path, "rb").read())
    pk = packets(raw)
    need(pk and pk[0][0] == 6 and [t for t, _ in pk].count(6) == 1, "the key file must hold exactly one primary key")
    need(not any(t in (5, 7, 14) for t, _ in pk), "the key file holds a subkey or a secret key")
    need(all(t in (2, 6, 12, 13) for t, _ in pk), "the key file holds an unexpected packet")
    body = pk[0][1]
    need(body[0] == 4 and body[5] == 19 and body[6] == 8 and body[7:15] == P256_OID, "not a v4 ECDSA P-256 key")
    fpr = v4_fingerprint(body)
    need(fpr == fingerprint, "the key file's fingerprint %s is not the authenticated %s" % (fpr, fingerprint))
    return raw


def subpackets(raw):
    out, pos = [], 0
    while pos < len(raw):
        o = raw[pos]
        need(pos + (1 if o < 192 else 2 if o < 255 else 5) <= len(raw), "subpacket length")
        if o < 192:
            n, pos = o, pos + 1
        elif o < 255:
            n, pos = ((o - 192) << 8) + raw[pos + 1] + 192, pos + 2
        else:
            n, pos = int.from_bytes(raw[pos + 1:pos + 5], "big"), pos + 5
            need(n >= 16320, "subpacket length")
        need(n >= 1 and pos + n <= len(raw), "subpacket length")
        out.append((raw[pos] & 0x7F, bool(raw[pos] & 0x80), raw[pos + 1:pos + n]))
        pos += n
    return out


def rule_o(sig):
    """Profile section 8 rule O, type 0x00: exactly one old-format v4 ECDSA/SHA-256 signature packet. Returns the
    hashed issuer fingerprint if the signature carries one, else None (rule O allows its absence; the signer is then
    established by gpgv with the sole authenticated key)."""
    need(len(sig) <= 1024 and len(sig) >= 2 and sig[0] in (0x88, 0x89), "not one unarmored old-format signature packet")
    n, h = (sig[1], 2) if sig[0] == 0x88 else (int.from_bytes(sig[1:3], "big"), 3)
    need(sig[0] == 0x88 or n > 255, "non-minimal length")
    need(h + n == len(sig), "trailing bytes or a second signature")
    b = sig[h:]
    need(b[:4] == b"\x04\x00\x13\x08", "not v4, type 0x00, ECDSA, SHA-256")
    hl = int.from_bytes(b[4:6], "big"); hashed = subpackets(b[6:6 + hl]); pos = 6 + hl
    ul = int.from_bytes(b[pos:pos + 2], "big"); subpackets(b[pos + 2:pos + 2 + ul]); pos += 2 + ul + 2
    vals = []
    for _ in range(2):
        bits = int.from_bytes(b[pos:pos + 2], "big"); k = (bits + 7) // 8
        need(1 <= bits <= 256, "MPI size"); v = int.from_bytes(b[pos + 2:pos + 2 + k], "big")
        need(v.bit_length() == bits, "non-minimal MPI"); vals.append(v); pos += 2 + k
    need(pos == len(b), "trailing bytes in the signature body")
    need(all(1 <= v < N for v in vals), "r or s out of range")
    created = [d for t, _, d in hashed if t == 2]
    ids = [d for t, _, d in hashed if t == 16]
    fps = [d for t, _, d in hashed if t == 33]
    need(len(created) == 1 and len(created[0]) == 4, "creation time")
    need(len(ids) <= 1 and all(len(d) == 8 for d in ids), "issuer id")
    need(len(fps) <= 1 and all(len(d) == 21 and d[0] == 4 for d in fps), "issuer fingerprint subpacket")
    need(not ids or not fps or ids[0] == fps[0][-8:], "issuer id and fingerprint disagree")
    for t, crit, _ in hashed:
        need(t != 3 and (t in (2, 16, 33) or not crit), "signature policy (expiry or unknown critical subpacket)")
    return fps[0][1:].hex().upper() if fps else None


# gpgv known-answer vectors: service/release-vectors cases 01, 03 and 07 (release-format; upstream 2.4.4 gives 0, !0, !0)
_KAT_RING = (  # sha256 6edf393e944a3c44dfbb84ee7dadc70a0500ea46a01b809398d02485539eaecf
    "mFIEat684hMIKoZIzj0DAQcCAwR8fp/PsT9LKQk+B6ryWePIjGm+kX5xT1cvlQBh7Xs3ClEjPcNQ3Wsm4f+gULnIxF7iYlf4DlaV"
    "dKGidOET+6JGtE5USFJPV0FXQVkgc3RhbmQtaW4gUFJPRFVDVElPTiBrZXkgKG5vdCBhIHJlbGVhc2Uga2V5KSA8dGhyb3dhd2F5"
    "LXByb2RAaW52YWxpZD6IkwQTEwgAOxYhBKJyVtgHKwBRk5oS6d5+c2WKsFUdBQJq3rziAhsDBQsJCAcCAiICBhUKCQgLAgQWAgMB"
    "Ah4HAheAAAoJEN5+c2WKsFUdamsBAIdE+HbDRKT8ny7VwOG4cPTVGn+eP5IzAb7Q834YNT+bAQDu9T3cJH6Rr6257AN1PJYMipR3"
    "cs7o6a1vwu/a7Jjxrw=="
)
_KAT_PARTS = (  # sha256 14f16b98c7bebef60da8a5139c35bfd6a7c4f3c443ab8c9891236c76d24f4d24
    "dGVzc2VyYS12MS1wYXJ0IFJFTEVBU0UuanNvbiAxMjU3CnsiY2F0YWxvZ19zaGEyNTYiOiIyZTU3YmY2ODkyOGIzNWI2ZWFiYzkw"
    "NzBkZTc4MmQzM2VhM2MxZjBkNWQxOGRmMGM2ZDY4NGEyOTY1YTVmMDFlIiwiZm9ybWF0IjoidGVzc2VyYS12MS1yZWxlYXNlLzEi"
    "LCJmcmVlemVfcmVjb3JkX3NoYTI1NiI6IjAwMDAwMDAwMDAwMDAwMDAwMDAwMDAwMDAwMDAwMDAwMDAwMDAwMDAwMDAwMDAwMDAw"
    "MDAwMDAwMDAwMDAwMDAiLCJuYW1lc3BhY2UiOiJQUk9EVUNUSU9OIiwicGFydHMiOnsiUkVMWUlORy1QQVJUWS50eHQiOiJhZjY5"
    "NTgwYzhiNmI4ZWYxNTA0NTcxMjIyNDk4YWFkYzM1MGM4YjdmNDYzZGExZTI2NWUwYzAzMDVmZTkyMmQzIiwiY2F0YWxvZy5qc29u"
    "IjoiMmU1N2JmNjg5MjhiMzViNmVhYmM5MDcwZGU3ODJkMzNlYTNjMWYwZDVkMThkZjBjNmQ2ODRhMjk2NWE1ZjAxZSIsImluc3Rh"
    "bGwuc2giOiJlN2JlNTU2MzljYzFkYzUwMTU3NGVhZDJjZWVmNWE0MWJkMTM3NmRhNzk1MzVjOTAwNWU4YWExMjhmMzM4OTJhIiwi"
    "cmVsZWFzZV9jb25zdGFudHMucHkiOiJhYmJiODIxYzU3OWM0YmRmNGIyOGRkNzA3MmNlMDk4MTQwZGZhYzU0YzRlNTRjOTU1ZDE1"
    "NDAxZGMwMjM3ODFlIiwicmVxdWlyZW1lbnRzLmxvY2siOiI0MTY5MzE3ZDcyMzcyZTQ1MTBlYWU5OTU4MjQ5ZmQyZmFmYjRjOTA2"
    "NGQwYTNhNmQxNGQ0OGMzMTY1OWM4YTc2Iiwic2hhMWRjL1NIQTFEQy1QSU4ubWQiOiI1ZTFmYTExZGU2MTFmNGE2ZmVlZjYwN2Mx"
    "MGU5OWU3YTY0YTZkZWRjOTg1NTE4YWNkMzUyMjNjOGJiMTZjZjRjIiwic2hhMWRjL3NoYTEuYyI6IjQ2Njg1YWE4NWNmNmQxNDJl"
    "NTE1YjAzZjkyMmQyMjU0ZDcyYTI3MWI5MWYxMzYyNWJkOTcyY2UxNmRjMTcxNDkiLCJ0cnVzdC5qc29uIjoiYzViMjZkMGZiNDIx"
    "Zjg5N2Q0MmM2MGQ3NGYxMjFjYzAwYjE2ZWM5N2JjM2IwNmYxM2UzNzNjMGU0NDQ4ZDhlMCIsInZlcmlmaWVyL3ZlcmlmeS5weSI6"
    "ImEyYjBjYzRkNzBjM2ZjOWVhYzJiZTVhODM5MmU4MTg5NzkyMTQ1OWY1OWFjZGEwZjg1YjBjMGYwYjI4MzU0MjIifSwicHJvZmls"
    "ZSI6InRlc3NlcmEtdjEtc3RyaWN0IiwicmVsZWFzZSI6IjEiLCJyZWxlYXNlX2tleV9zdWNjZXNzb3IiOm51bGwsInNvdXJjZV9j"
    "b21taXQiOiIwMDAwMDAwMDAwMDAwMDAwMDAwMDAwMDAwMDAwMDAwMDAwMDAwMDAwIiwidHJ1c3RfY29uZmlnX3NoYTI1NiI6ImM1"
    "YjI2ZDBmYjQyMWY4OTdkNDJjNjBkNzRmMTIxY2MwMGIxNmVjOTdiYzNiMDZmMTNlMzczYzBlNDQ0OGQ4ZTAiLCJ0cnVzdF9jb25m"
    "aWdfdmVyc2lvbiI6IjAifQp0ZXNzZXJhLXYxLXBhcnQgUkVMWUlORy1QQVJUWS50eHQgMzgKVEhST1dBV0FZIHN0YW5kLWluIHJl"
    "bHlpbmctcGFydHkgdGV4dAoKdGVzc2VyYS12MS1wYXJ0IGNhdGFsb2cuanNvbiAzMwp7IlRIUk9XQVdBWSI6InN0YW5kLWluIGNh"
    "dGFsb2cifQoKdGVzc2VyYS12MS1wYXJ0IGluc3RhbGwuc2ggNDQKIyEvYmluL3NoCmVjaG8gVEhST1dBV0FZIHN0YW5kLWluIGlu"
    "c3RhbGxlcgoKdGVzc2VyYS12MS1wYXJ0IHJlbGVhc2VfY29uc3RhbnRzLnB5IDI3MgpOQU1FU1BBQ0UgPSAiUFJPRFVDVElPTiIK"
    "VFJVU1RfU0hBMjU2ID0gImM1YjI2ZDBmYjQyMWY4OTdkNDJjNjBkNzRmMTIxY2MwMGIxNmVjOTdiYzNiMDZmMTNlMzczYzBlNDQ0"
    "OGQ4ZTAiCkNBVEFMT0dfU0hBMjU2ID0gIjJlNTdiZjY4OTI4YjM1YjZlYWJjOTA3MGRlNzgyZDMzZWEzYzFmMGQ1ZDE4ZGYwYzZk"
    "Njg0YTI5NjVhNWYwMWUiCkNBVEFMT0dfQllURVMgPSBiJ3siVEhST1dBV0FZIjoic3RhbmQtaW4gY2F0YWxvZyJ9XG4nClVOSUNP"
    "REVfVkVSU0lPTiA9ICIxNi4wLjAiCgp0ZXNzZXJhLXYxLXBhcnQgcmVxdWlyZW1lbnRzLmxvY2sgMjgKIyBUSFJPV0FXQVkgZGVw"
    "ZW5kZW5jeSBsb2NrCgp0ZXNzZXJhLXYxLXBhcnQgc2hhMWRjL1NIQTFEQy1QSU4ubWQgMjMKVEhST1dBV0FZIHN0YW5kLWluIHBp"
    "bgoKdGVzc2VyYS12MS1wYXJ0IHNoYTFkYy9zaGExLmMgNDEKLyogVEhST1dBV0FZIHN0YW5kLWluIHZlbmRvcmVkIHNvdXJjZSAq"
    "LwoKdGVzc2VyYS12MS1wYXJ0IHRydXN0Lmpzb24gNTIKeyJUSFJPV0FXQVkiOiJzdGFuZC1pbiB0cnVzdCBjb25maWciLCJ2ZXJz"
    "aW9uIjoiMCJ9Cgp0ZXNzZXJhLXYxLXBhcnQgdmVyaWZpZXIvdmVyaWZ5LnB5IDQyCnByaW50KCdUSFJPV0FXQVkgc3RhbmQtaW4g"
    "dmVyaWZpZXIgY29kZScpCgo="
)
_KAT_SIG_VALID = (  # sha256 9fa670a07771953dbcb651f7cd56fdfc001fbb53762ea0b49b02e28d8a4f329e
    "iHUEABMIAB0WIQSiclbYBysAUZOaEunefnNlirBVHQUCat684wAKCRDefnNlirBVHfUBAP9GGiZ420MYDgesmlNJuebrLEJvMrcZ"
    "VuMq3NcpvqjzwAEA32xRywfgmXDIO6b1jkrZnXH2pT/JFDhHx4s9wkkkzlY="
)
_KAT_SIG_WRONG_KEY = (  # sha256 fd6503a82edde8c8b29170e298695741dffd12a4a0debcbc6853d5ac42252591
    "iHUEABMIAB0WIQTCPlPryHS4evFbULBTZigj6vAZPwUCat684wAKCRBTZigj6vAZP2saAP9sJaMqyqB/EharTuURpVsu0qfnDrqC"
    "W/ESFV+9sT7zrQD9FYuVRhObL4qr6emTGUDJhQXGOhpGAl2c9YEQCxn0tHg="
)
_KAT_SIG_CORRUPTED = (  # sha256 9b18ccd75b9904106416fb0cf27b0b978b007c160f0dbbdf4e862e798cd68658
    "iHUEABMIAB0WIQSiclbYBysAUZOaEunefnNlirBVHQUCat684wAKCRDefnNlirBVHfUBAP9GGiZ420MYDgesmlNJuebrLEJvMrcZ"
    "VuMq3NcpvqjzwAEA32xRywfgmXDIO6b1jkrZnXH2pT/JFDhHx4s9wkkkzlc="
)

GPGV_VERSION = "gpgv (GnuPG) 2.4.4"


def _tool(name, what):
    """-> (resolved path, SHA-256 of its bytes). The digest binds the qualified executable to the one later run."""
    path = shutil.which(name)
    need(path is not None, "%s not found: %s" % (what, name))
    path = os.path.realpath(path)
    with open(path, "rb") as f:
        return path, sha(f.read())


def _same_tool(tool, what):
    with open(tool[0], "rb") as f:
        need(sha(f.read()) == tool[1], "%s changed after qualification" % what)


def qualify_gpgv(gpgv):
    """R3's pin, enforced (Codex acquire r1 H1, r2): the gpgv used must report upstream 2.4.4 and reproduce upstream's
    exact exit statuses on three release-format vectors built into this tool (valid 0, wrong key 2, corrupted 1). The
    vectors run under the same file names as the real check. It runs on every call: no cache, and the binary's digest
    is returned so the verification step can confirm it runs the same bytes. Scope: this catches a missing, wrong,
    misconfigured or always-yes gpgv. It cannot catch a binary built to recognise these vectors and lie about others;
    the relying party's gpgv is part of what it must already trust, and the sitting qualifies its binary on all nine
    cases (service/release-vectors/run.py). Returns (path, digest)."""
    tool = _tool(gpgv, "gpgv")
    v = subprocess.run([tool[0], "--version"], capture_output=True, text=True)
    first = (v.stdout.splitlines() or [""])[0].strip()
    need(v.returncode == 0 and first == GPGV_VERSION, "gpgv is not the pinned 2.4.4 (it reports %r)" % first[:60])
    ring, parts = (base64.b64decode("".join(x)) for x in (_KAT_RING, _KAT_PARTS))
    for sig_b64, want in ((_KAT_SIG_VALID, 0), (_KAT_SIG_WRONG_KEY, 2), (_KAT_SIG_CORRUPTED, 1)):
        with tempfile.TemporaryDirectory() as home:
            os.chmod(home, 0o700)
            paths = {}
            for name, b in (("release.pgp", ring), ("archive", parts), ("archive.sig", base64.b64decode("".join(sig_b64)))):
                paths[name] = os.path.join(home, name)
                with open(paths[name], "xb") as f:
                    f.write(b)
            r = subprocess.run([tool[0], "--homedir", home, "--keyring", paths["release.pgp"], paths["archive.sig"],
                                paths["archive"]], capture_output=True, text=True)
        need(r.returncode == want, "gpgv failed its known-answer check (exit %d, upstream gives %d)" % (r.returncode, want))
    return tool


def verify_bytes(data, sig, fingerprint, key_path, gpgv="gpgv"):
    """R3 over bytes already read once: gpgv sees only a private copy written from these same bytes (review H2)."""
    need(re.fullmatch(r"[0-9A-F]{40}", fingerprint), "the fingerprint must be 40 uppercase hex, no spaces")
    issuer = rule_o(sig)
    need(issuer in (None, fingerprint), "signed by %s, not by the authenticated key %s" % (issuer, fingerprint))
    # Profile section 8: the stored left 16 bits must equal the signed hash's (Codex first-accept r1; gpgv 2.4.4
    # accepts a valid signature with a wrong prefix). rule_o has already established the layout read here.
    h = 2 if sig[0] == 0x88 else 3; b = sig[h:]
    hl = int.from_bytes(b[4:6], "big"); ul = int.from_bytes(b[6 + hl:8 + hl], "big")
    digest = hashlib.sha256(data + b[:6 + hl] + b"\x04\xff" + (6 + hl).to_bytes(4, "big")).digest()
    need(b[8 + hl + ul:10 + hl + ul] == digest[:2], "rule O: the hash prefix does not match")
    ring = release_key(key_path, fingerprint)
    tool = qualify_gpgv(gpgv)
    with tempfile.TemporaryDirectory() as home:
        os.chmod(home, 0o700)
        paths = {}
        for name, b in (("release.pgp", ring), ("archive", data), ("archive.sig", sig)):
            paths[name] = os.path.join(home, name)
            with open(paths[name], "xb") as f:
                f.write(b)
        _same_tool(tool, "gpgv")
        r = subprocess.run([tool[0], "--homedir", home, "--keyring", paths["release.pgp"], paths["archive.sig"],
                            paths["archive"]], capture_output=True, text=True)
    need(r.returncode == 0, "gpgv refused (exit %d): %s" % (r.returncode, r.stderr.strip().splitlines()[-1:]))
    return fingerprint


def verify_sig(archive_path, sig_path, fingerprint, key_path, gpgv="gpgv"):
    return verify_bytes(open(archive_path, "rb").read(), open(sig_path, "rb").read(), fingerprint, key_path, gpgv)


SLH_SIG_LEN = 29792                                         # SLH-DSA-SHA2-256s (FIPS 205), A14 R3a
SLH_SPKI_PREFIX = bytes.fromhex("3050300b0609608648016503040318034100")   # SPKI, OID 2.16.840.1.101.3.4.3.24


# SLH-DSA-SHA2-256s known-answer vector (throwaway key, private half destroyed after signing): valid -> verified;
# the same signature with one byte flipped -> refused.
_SLH_KAT_PUB = (  # sha256 2d72a948755fa8f8287f38c5f3ae3333abcb18304438fea83c11ad7979b89cc4
    "MFAwCwYJYIZIAWUDBAMYA0EAjrB/nXvHbuvxea0iDKfhzpIHW+9fh4O2aotQU6l9v4GNynVeArqIJzMdF/bj3aKg/NWrUKfmLVqw"
    "aqGFyAKVxQ=="
)
_SLH_KAT_MSG = (  # sha256 01a1873aff854e1367ff353e428a27ca5de5b4d65028213c8990d1c00b95954c
    "dGVzc2VyYSByZWxlYXNlLXRvb2wgU0xILURTQSBrbm93bi1hbnN3ZXIgdmVjdG9yLCBBMTQgUjNhCg=="
)
_SLH_KAT_SIG = (  # sha256 db374da3deb517047bc9869836a5e0ef2a4347c29463161154a1b50840cc80ef
    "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"
    "Rsegfqk9TOHLQs/F0AOg7cQ="
)


def _openssl_verify(openssl, home, pub, msg, sig):
    """Same file names as verify_slh. -> (exit status, stdout)."""
    paths = {}
    for name, b in (("key.der", pub), ("archive", msg), ("archive.slhdsa.sig", sig)):
        paths[name] = os.path.join(home, name)
        with open(paths[name], "xb") as f:
            f.write(b)
    r = subprocess.run([openssl, "pkeyutl", "-verify", "-pubin", "-keyform", "DER", "-inkey", paths["key.der"],
                        "-rawin", "-in", paths["archive"], "-sigfile", paths["archive.slhdsa.sig"]],
                       capture_output=True, text=True)
    return r.returncode, r.stdout


def qualify_openssl(openssl):
    """The R3a verifier, qualified as gpgv is (Codex acquire r1 M, r2): OpenSSL 3.5 or later (the first with SLH-DSA
    in its default provider); a built-in SLH-DSA-SHA2-256s signature must give exit 0 and "Signature Verified
    Successfully", and the same signature with one byte flipped exit 1 and "Signature Verification Failure". No cache;
    the digest is returned and rechecked before the real verification. Same scope limits as qualify_gpgv."""
    tool = _tool(openssl, "openssl")
    v = subprocess.run([tool[0], "version"], capture_output=True, text=True)
    m = re.match(r"OpenSSL (\d+)\.(\d+)\.(\d+)", v.stdout)
    need(v.returncode == 0 and m and (int(m.group(1)), int(m.group(2))) >= (3, 5),
         "openssl is not 3.5 or later (it reports %r)" % v.stdout.strip()[:60])
    pub, msg, sig = (base64.b64decode("".join(x)) for x in (_SLH_KAT_PUB, _SLH_KAT_MSG, _SLH_KAT_SIG))
    bad = sig[:-1] + bytes([sig[-1] ^ 1])
    for s_, want_rc, want_text in ((sig, 0, "Signature Verified Successfully"), (bad, 1, "Signature Verification Failure")):
        with tempfile.TemporaryDirectory() as home:
            os.chmod(home, 0o700)
            rc, out = _openssl_verify(tool[0], home, pub, msg, s_)
        need(rc == want_rc and want_text in out,
             "openssl failed its SLH-DSA known-answer check (exit %d, expected %d with %r)" % (rc, want_rc, want_text))
    return tool


def verify_slh(data, slh_sig, slh_pub, slh_fp, openssl="openssl"):
    """A14 R3a over bytes already read once: the SLH-DSA-SHA2-256s signature (pure mode, empty context) over the exact
    archive bytes, under the key whose DER SPKI hashes to the out-of-band fingerprint (R5a). OpenSSL sees only a
    private copy written from these same bytes."""
    need(re.fullmatch(r"[0-9a-f]{64}", slh_fp), "the SLH-DSA fingerprint must be 64 lowercase hex")
    need(sha(slh_pub) == slh_fp, "the SLH-DSA key bytes do not hash to the authenticated fingerprint")
    need(len(slh_pub) == len(SLH_SPKI_PREFIX) + 64 and slh_pub.startswith(SLH_SPKI_PREFIX),
         "the SLH-DSA key is not an SLH-DSA-SHA2-256s public key")
    need(len(slh_sig) == SLH_SIG_LEN, "the SLH-DSA signature is %d bytes, not %d" % (len(slh_sig), SLH_SIG_LEN))
    tool = qualify_openssl(openssl)
    with tempfile.TemporaryDirectory() as home:
        os.chmod(home, 0o700)
        paths = {}
        for name, b in (("key.der", slh_pub), ("archive", data), ("archive.slhdsa.sig", slh_sig)):
            paths[name] = os.path.join(home, name)
            with open(paths[name], "xb") as f:
                f.write(b)
        _same_tool(tool, "openssl")
        r = subprocess.run([tool[0], "pkeyutl", "-verify", "-pubin", "-keyform", "DER", "-inkey", paths["key.der"],
                            "-rawin", "-in", paths["archive"], "-sigfile", paths["archive.slhdsa.sig"]],
                           capture_output=True, text=True)
    need(r.returncode == 0 and "Signature Verified Successfully" in r.stdout,
         "OpenSSL refused the SLH-DSA signature (exit %d)" % r.returncode)
    return slh_fp


def read_sig(path, what):
    try:
        b = open(path, "rb").read()
    except OSError as e:
        raise Refused("RELEASE_SIG: the %s is missing or unreadable (%s)" % (what, type(e).__name__))
    need(b, "RELEASE_SIG: the %s is empty" % what)
    return b


def acquire(archive_path, sig_path, fingerprint, key_path, slh_sig_path, slh_key_path, slh_fp, out=None,
            gpgv="gpgv", openssl="openssl", namespace="PRODUCTION", install=True):
    """Release 2 and later (A14): read the archive and both signatures once; both R3 (P-256, rule O, pinned gpgv) and
    R3a (SLH-DSA) must verify over those same bytes before anything is parsed further, unpacked or executed. Any
    signature failure is RELEASE_SIG; there is no fallback to one signature; release 1 is not accepted here.
    Returns (manifest, sha256 of the bytes consumed)."""
    data = open(archive_path, "rb").read()
    sig = read_sig(sig_path, "OpenPGP signature")
    slh_sig = read_sig(slh_sig_path, "SLH-DSA signature")
    slh_pub = read_sig(slh_key_path, "SLH-DSA public key")
    for check in (lambda: verify_bytes(data, sig, fingerprint, key_path, gpgv),
                  lambda: verify_slh(data, slh_sig, slh_pub, slh_fp, openssl)):
        try:
            check()
        except Refused as e:
            raise Refused(str(e) if str(e).startswith("RELEASE_SIG: ") else "RELEASE_SIG: %s" % e)
        except (OSError, ValueError, IndexError, subprocess.SubprocessError) as e:
            raise Refused("RELEASE_SIG: %s: %s" % (type(e).__name__, e))
    parts = parse_archive(data)
    m, _, _ = check_bindings(parts)
    need(m["release"] != "1", "RELEASE_SIG: release 1 is not accepted on the dual-signature path (A14.1(c))")
    need(m.get("release_key_successor") is None, "release_key_successor must be null from release 2 (A14.1(d))")
    need(m["namespace"] == namespace, "the archive's namespace is %s, not the expected %s" % (m["namespace"], namespace))
    if out is not None:
        unpack(parts, out)
        if install:
            root = os.path.realpath(out)
            env = dict(os.environ, TESSERA_ACQUIRED_ROOT=root)
            r = subprocess.run(["bash", os.path.join(root, *V.split("/"), "install.sh")], env=env)
            need(r.returncode == 0, "install.sh failed (exit %d) in %s" % (r.returncode, root))
    return m, sha(data)


def unpack(parts, out):
    os.makedirs(out)                                       # must be new
    for p, b in parts.items():
        dest = os.path.join(out, *p.split("/"))
        os.makedirs(os.path.dirname(dest), exist_ok=True)
        with open(dest, "xb") as f:
            f.write(b)


def bindings(root):
    """install.sh, before it writes anything: the tree holds exactly RELEASE.json and the manifest's parts (no extra,
    missing or linked file), and every R2 equality holds over the bytes read here."""
    found = set()
    for d, dirs, files in os.walk(root):
        for x in dirs + files:
            full = os.path.join(d, x)
            need(not os.path.islink(full), "a link in the release tree: " + os.path.relpath(full, root))
        for x in files:
            full = os.path.join(d, x)
            need(os.path.isfile(full), "not a regular file: " + os.path.relpath(full, root))
            found.add(os.path.relpath(full, root).replace(os.sep, "/"))
    raw = open(os.path.join(root, "RELEASE.json"), "rb").read()
    m = load_json(raw, "RELEASE.json")
    need(isinstance(m, dict) and isinstance(m.get("parts"), dict), "RELEASE.json")
    want = set(m["parts"]) | {"RELEASE.json"}
    need(found == want, "the tree is not exactly the release: extra %s, missing %s"
         % (sorted(found - want)[:5], sorted(want - found)[:5]))
    parts = {"RELEASE.json": raw}
    for p in m["parts"]:
        need(isinstance(p, str) and HEADER.fullmatch(("tessera-v1-part %s 0\n" % p).encode()), "bad path")
        parts[p] = open(os.path.join(root, *p.split("/")), "rb").read()
    _, _, cpath = check_bindings(parts)
    return cpath


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="cmd", required=True)
    b = sub.add_parser("build"); b.add_argument("--repo", default="."); b.add_argument("--commit", required=True)
    b.add_argument("--namespace", default="PRODUCTION", choices=("PRODUCTION", "TEST"))
    b.add_argument("--release", default="1"); b.add_argument("--out", required=True)
    f = sub.add_parser("diff"); f.add_argument("--repo", default="."); f.add_argument("--base", required=True)
    f.add_argument("--commit", required=True); f.add_argument("--release", default="1"); f.add_argument("--out", required=True)
    e = sub.add_parser("baseline"); e.add_argument("--repo", default="."); e.add_argument("--commit", required=True)
    e.add_argument("--source", required=True)
    c = sub.add_parser("check"); c.add_argument("archive"); c.add_argument("--repo", default=".")
    s = sub.add_parser("sources"); s.add_argument("archive")
    n = sub.add_parser("inspect"); n.add_argument("archive")
    for name in ("verify-sig", "acquire"):
        v = sub.add_parser(name); v.add_argument("archive"); v.add_argument("sig")
        v.add_argument("--fingerprint", required=True); v.add_argument("--key", required=True)
        v.add_argument("--gpgv", default="gpgv")
        if name == "acquire":
            v.add_argument("--out"); v.add_argument("--namespace", default="PRODUCTION", choices=("PRODUCTION", "TEST"))
            v.add_argument("--slh-sig", required=True); v.add_argument("--slh-key", required=True)
            v.add_argument("--slh-fingerprint", required=True); v.add_argument("--openssl", default="openssl")
    k = sub.add_parser("constants"); k.add_argument("--trust", required=True); k.add_argument("--catalog", required=True)
    k.add_argument("--namespace", default="PRODUCTION", choices=("PRODUCTION", "TEST")); k.add_argument("--out", required=True)
    i = sub.add_parser("bindings"); i.add_argument("root")
    q = sub.add_parser("pins"); q.add_argument("--trust", required=True); q.add_argument("--heights", required=True)
    a = ap.parse_args(argv)
    try:
        if a.cmd == "build":
            need(DEC.fullmatch(a.release) and a.release != "0", "release number")
            name, data = build(a.repo, a.commit, a.namespace, a.release)
            os.makedirs(a.out, exist_ok=True)
            with open(os.path.join(a.out, name), "xb") as fh:
                fh.write(data)
            print("BUILT %s  sha256 %s" % (name, groups(sha(data), 8)))
        elif a.cmd == "diff":
            text, line = diff(a.repo, a.base, a.commit, a.release)
            with open(a.out, "xb") as fh:
                fh.write(text)
            print(line)
        elif a.cmd == "baseline":
            baseline(a.repo, a.commit, a.source)
        elif a.cmd == "check":
            check(a.archive, a.repo)
        elif a.cmd == "sources":
            sources(a.archive)
        elif a.cmd == "inspect":
            data = open(a.archive, "rb").read()
            m, _, _ = check_bindings(parse_archive(data))
            print("INSPECT PASS: %s release %s, %d parts, R2 bindings hold." % (m["namespace"], m["release"], len(m["parts"]) + 1))
            print("  sha256 %s" % groups(sha(data), 8))
        elif a.cmd == "verify-sig":
            verify_sig(a.archive, a.sig, a.fingerprint, a.key, a.gpgv)
            print("SIGNATURE PASS: rule O, signer %s, gpgv exit 0 with only that key." % groups(a.fingerprint))
        elif a.cmd == "acquire":
            m, h = acquire(a.archive, a.sig, a.fingerprint, a.key, a.slh_sig, a.slh_key, a.slh_fingerprint, a.out,
                           a.gpgv, a.openssl, a.namespace)
            print("ACQUIRED %s release %s, sha256 %s%s" % (m["namespace"], m["release"], groups(h, 8),
                  "; unpacked into %s and installed" % a.out if a.out else "; not unpacked (no --out)"))
        elif a.cmd == "constants":
            trust, catalog = open(a.trust, "rb").read(), open(a.catalog, "rb").read()
            with open(a.out, "xb") as fh:
                fh.write(constants_source(a.namespace, trust, catalog))
        elif a.cmd == "pins":
            need(all(DEC.fullmatch(x) for x in a.heights.split(",")), "heights: comma-separated decimals")
            pins_cmd(a.trust, [int(x) for x in a.heights.split(",")])
        elif a.cmd == "bindings":
            print(bindings(a.root))
    except Refused as e:
        print("REFUSED: %s" % e, file=sys.stderr)
        return 1
    except (OSError, ValueError, KeyError, subprocess.CalledProcessError) as e:
        print("REFUSED: %s: %s" % (type(e).__name__, e), file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
