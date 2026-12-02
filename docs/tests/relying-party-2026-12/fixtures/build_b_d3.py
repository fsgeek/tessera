#!/usr/bin/env python3
"""Build relying-party fixtures b (reattribution under attacker keys) and d3 (one-attacker-identity clone, git
channel removed) from a-honest.receipt.json, using the production verifier's codec for every encoding.

Run:  service/verifier/.venv/bin/python docs/tests/relying-party-2026-12/fixtures/build_b_d3.py

Construction follows prototype/conformance/cases.py:167-188 (A-b, A-d3): the attacker re-signs the honest content
under its own keys with its own manifest; DNS evidence (and, for b, git evidence) stays the honest evidence.
d3 additionally removes the git member and uses one attacker seed for both slots.

Determinism: attacker keys come from fixed seeds (below) and the ECDSA (gpg slot) signatures are RFC 6979
deterministic. ML-DSA-65 signatures from `cryptography` are hedged (fresh randomness per signature) and cannot be
made deterministic through its API, so a rebuild gives the same keys, fingerprints, manifest and frames but
different (equally valid) kms-slot signature bytes, and therefore a different a_sig and receipt_anchor proof.
The committed .receipt.json files are the artifacts of record.
"""
import base64, copy, hashlib, json, sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[3]
sys.path.insert(0, str(ROOT / "service" / "verifier"))
from cryptography.hazmat.primitives import hashes, serialization as ser
from cryptography.hazmat.primitives.asymmetric import ec, mldsa, utils
from tessera_verify.codec import (HYBRID_ALG, MLDSA65_SPKI, N, frame, jcs, read_anchor,
                                  registered_codecs, shahex)
from tessera_verify.anchors import MAGIC, PENDING, parse_ots

REG = registered_codecs(HYBRID_ALG)
SIG_TIME = bytes.fromhex("6b04424b")          # the honest receipt's creation-time subpacket value
GPG_KEY_CTIME = bytes.fromhex("6ae4f7ac")      # the honest gpg key packet's creation time
GPG_PREFIX = bytes.fromhex("13082a8648ce3d0301070203")  # algo 19, OID, MPI bit length 515
CAL_URI = b"https://alice.btc.calendar.opentimestamps.org"


def sha(b): return hashlib.sha256(b).digest()


class Attacker:
    def __init__(self, label_kms, label_gpg):
        self.kms = mldsa.MLDSA65PrivateKey.from_seed_bytes(sha(b"tessera-rp-fixture/" + label_kms.encode() + b"/mldsa"))
        d = int.from_bytes(sha(b"tessera-rp-fixture/" + label_gpg.encode() + b"/p256"), "big") % (N - 1) + 1
        self.gpg = ec.derive_private_key(d, ec.SECP256R1())
        pub = self.kms.public_key().public_bytes(ser.Encoding.Raw, ser.PublicFormat.Raw)
        self.kms_key = MLDSA65_SPKI + pub                                   # 1974 bytes
        pt = self.gpg.public_key().public_bytes(ser.Encoding.X962, ser.PublicFormat.UncompressedPoint)
        self.gpg_key = b"\x04" + GPG_KEY_CTIME + GPG_PREFIX + pt           # 82 bytes
        assert len(self.kms_key) == 1974 and len(self.gpg_key) == 82
        self.kms_fp = "spki-sha256:" + shahex(self.kms_key)
        self.gpg_fp = "gpg-sha256:" + shahex(self.gpg_key)
        self.v4 = hashlib.sha1(b"\x99" + len(self.gpg_key).to_bytes(2, "big") + self.gpg_key).digest()

    def kms_sign(self, doc): return self.kms.sign(doc, context=b"")

    def gpg_sign(self, doc):
        def sp(t, d): return bytes([len(d) + 1, t]) + d
        hashed = sp(33, b"\x04" + self.v4) + sp(2, SIG_TIME)
        unhashed = sp(16, self.v4[-8:])
        header = b"\x04\x00\x13\x08" + len(hashed).to_bytes(2, "big") + hashed
        trailer = header + b"\x04\xff" + len(header).to_bytes(4, "big")
        digest = sha(doc + trailer)
        r, s = utils.decode_dss_signature(self.gpg.sign(digest, ec.ECDSA(utils.Prehashed(hashes.SHA256()), deterministic_signing=True)))
        def mpi(v): return v.bit_length().to_bytes(2, "big") + v.to_bytes((v.bit_length() + 7) // 8, "big")
        body = header + len(unhashed).to_bytes(2, "big") + unhashed + digest[:2] + mpi(r) + mpi(s)
        assert len(body) <= 255
        return b"\x88" + bytes([len(body)]) + body


def b64(x): return base64.b64encode(x).decode()


def reattribute(honest, att, drop_git):
    bundle = copy.deepcopy(honest)
    L = bundle["layers"][0]
    old = read_anchor(base64.b64decode(L["a_sig"]), REG)
    # new manifest naming the attacker's keys (same alg, issuer, version as the honest one)
    man = json.loads(base64.b64decode(L["manifest"])[len(b"\x13tessera-v1/manifest\x00\x01") + 4:])
    man["key_fp"], man["sset"] = att.kms_fp, [att.gpg_fp]
    man_raw = frame("tessera-v1/manifest", jcs(man))
    # the same attested common (content etc.), pointing at the new manifest; one frame per slot
    frames, sigs = [], []
    for slot, signer, fp in (("kms", att.kms_sign, att.kms_fp), ("gpg", att.gpg_sign, att.gpg_fp)):
        obj = copy.deepcopy(old[0][1])
        obj["common"]["manifest_sha256"] = shahex(man_raw)
        obj["signer"]["key_fp"] = fp
        f = frame("tessera-v1/attest", jcs(obj))
        frames.append(f); sigs.append(signer(f))
    a_sig = bytes([len("tessera-v1/receipt-anchor-sig")]) + b"tessera-v1/receipt-anchor-sig" + b"\x02"
    for f, s in zip(frames, sigs):
        a_sig += len(f).to_bytes(4, "big") + f + len(s).to_bytes(4, "big") + s
    L["a_sig"], L["manifest"] = b64(a_sig), b64(man_raw)
    L["keys"] = {"kms": b64(att.kms_key), "gpg": b64(att.gpg_key)}
    L["possession"] = {"kms": b64(att.kms_sign(man_raw)), "gpg": b64(att.gpg_sign(man_raw))}
    # The honest receipt_anchor proof is over the honest a_sig and cannot cover this one. The attacker stamps its own
    # a_sig with a calendar server; the Bitcoin attestation is not available to it here, so the proof is pending-only.
    payload = bytes([len(CAL_URI)]) + CAL_URI
    ots = MAGIC + b"\x01\x08" + sha(a_sig) + b"\x00" + PENDING + bytes([len(payload)]) + payload
    assert parse_ots(ots).digest == sha(a_sig)
    L["receipt_anchor"]["ots"] = b64(ots)
    if drop_git:
        del L["git"]
    return bundle


def main():
    honest = json.loads((HERE / "a-honest.receipt.json").read_text())
    assert jcs(honest) == (HERE / "a-honest.receipt.json").read_bytes()
    for name, att, drop in (("b-attacker-keys", Attacker("attacker-kms", "attacker-gpg"), False),
                            ("d3-one-key-clone", Attacker("attacker-single", "attacker-single"), True)):
        out = reattribute(honest, att, drop)
        (HERE / f"{name}.receipt.json").write_bytes(jcs(out))
        print(name, shahex((HERE / f"{name}.receipt.json").read_bytes()))


if __name__ == "__main__":
    main()
