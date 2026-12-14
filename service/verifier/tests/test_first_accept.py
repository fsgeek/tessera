"""Black-box specification tests for Release 2 first-acceptance (`first-accept.sh`).

Written strictly from the published specifications without reading `first-accept.sh`:
  - docs/release-2-FIRST-ACCEPTANCE.md ("Procedure", post-Codex r1 revision)
  - docs/phase-0-prereg-amendment-14.md ("A14": A14.2(2) last three bullets, A14.3)
  - docs/reviews/release-2/CODEX-first-accept-r1.md ("Codex r1" concrete refusal inputs)

A14.3 Vector-to-Test Coverage Matrix
====================================

1. "both signatures valid -> accepted"
   - test_both_signatures_valid
   - test_both_signatures_valid_armored_p256_key
   - test_both_signatures_valid_p256_fp_case_and_spaces
   - test_custom_p256_signer_baseline_accepted
   - test_out_on_success_matches_release_tool_unpack
   - test_out_on_success_does_not_execute_install_sh

2. "each signature missing, extra, malformed, invalid, or by another key -> RELEASE_SIG"
   - P-256 (--sig):
     * test_p256_sig_missing
     * test_p256_sig_empty
     * test_p256_sig_extra_concatenated
     * test_p256_sig_malformed (garbage, truncated)
     * test_p256_sig_88_00_refused_cleanly
     * test_p256_sig_invalid
     * test_p256_sig_by_another_key
   - SLH-DSA (--slh-sig):
     * test_slh_sig_missing
     * test_slh_sig_empty
     * test_slh_sig_extra_concatenated
     * test_slh_sig_malformed (ascii_garbage, all_zeros_29792)
     * test_slh_sig_invalid
     * test_slh_sig_by_another_key

3. "the two signatures over different archives -> RELEASE_SIG"
   - test_signatures_over_different_archives_p256_matches_slh_other
   - test_signatures_over_different_archives_slh_matches_p256_other
   - test_both_signatures_over_different_archive_than_presented

4. "a 29,793-byte or truncated SLH-DSA file -> RELEASE_SIG"
   - test_slh_sig_29793_bytes (nul, newline)
   - test_slh_sig_truncated (29791, 1024)

5. "a candidate claiming to be release 1 -> refused on this path"
   - test_release_1_candidate_single_signed_refused
   - test_release_1_candidate_dual_signed_refused

6. "a substituted release tool inside a correctly signed-by-one-key archive -> refused before execution"
   - test_substituted_release_tool_p256_only_refused_before_unpack_or_exec
   - test_substituted_release_tool_slh_only_refused_before_unpack_or_exec

7. "disagreeing bootstrap fingerprints -> stop"
   - test_disagreeing_p256_fingerprints_stop
   - test_disagreeing_slh_fingerprints_stop
   - test_disagreeing_p256_bootstrap_agrees_with_one_channel_stop (3 pairs)
   - test_disagreeing_slh_bootstrap_agrees_with_one_channel_stop (3 pairs)

8. "a P-256 signature that gpgv accepts but rule O rejects -> RELEASE_SIG"
   - test_rule_o_rejects_armored_that_gpgv_accepts
   - test_rule_o_rejects_concatenated_that_gpgv_accepts
   - test_rule_o_rejects_new_format_header_that_gpgv_accepts
   - test_rule_o_rejects_non_minimal_length_that_gpgv_accepts
   - test_rule_o_rejects_non_shortest_subpacket_length_that_gpgv_accepts
   - test_rule_o_rejects_wrong_hash_prefix_that_gpgv_accepts
   - test_rule_o_rejects_duplicate_hashed_creation_time_subpacket
   - test_rule_o_rejects_unknown_critical_hashed_subpacket (type 27, type 100)

9. "the archive replaced at the download path after the checks -> unpacking uses the checked private copy, or refuses"
   - test_archive_replaced_during_gpgv_uses_private_copy
   - test_archive_replaced_during_openssl_uses_private_copy

Additional first-acceptance procedure & Codex r1 vectors (Steps 1-9 & CLI):
   - Key validation (Step 4 & Step 7):
     * test_p256_key_with_subkey
     * test_p256_key_leading_trust_packet_refused
     * test_p256_key_wrong_fingerprint
     * test_p256_sig_and_key_both_other_wrong_fingerprint
     * test_slh_key_wrong_fingerprint
     * test_slh_sig_and_key_both_other_wrong_fingerprint
     * test_slh_key_other_variant_shake_256s
   - Archive & manifest validation (Step 7a):
     * test_archive_trailing_bytes_refused
     * test_archive_part_header_nul_before_newline_refused
     * test_archive_empty_path_component_or_trailing_slash_refused (A//B, A/)
     * test_archive_file_also_directory_refused (a and a/b)
     * test_manifest_nested_decoy_refused (codex_decoy, full_keys_nested_release_1, full_keys_nested_non_null_successor)
     * test_manifest_release_01_refused
   - CLI options & tool qualification (Steps 1-2 & CLI):
     * test_only_one_p256_channel_error
     * test_only_one_slh_channel_error
     * test_missing_single_fingerprint_option_error (all 6 options)
     * test_duplicate_fingerprint_option_error (--p256-orcid, --slh-orcid)
     * test_malformed_fingerprint_error (p256_too_short, p256_non_hex, slh_too_short, slh_non_hex, slh_with_spaces)
     * test_removed_gpgv_sha256_option_error
     * test_system_gpgv_248_refused
     * test_gpgv_244_failing_vectors_refused
   - Output directory safety (Step 9 & CLI):
     * test_out_existing_directory_refused
     * test_out_dangling_symlink_refused

Pre-Run Predictions (r2, committed before first execution against revised `first-accept.sh`)
============================================================================================

Existing tests (updated to 6 named fingerprint options):
- test_both_signatures_valid: PASS
- test_both_signatures_valid_armored_p256_key: PASS
- test_both_signatures_valid_p256_fp_case_and_spaces: PASS
- test_p256_sig_missing: PASS
- test_p256_sig_empty: PASS
- test_p256_sig_extra_concatenated: PASS
- test_p256_sig_malformed[garbage]: PASS
- test_p256_sig_malformed[truncated]: PASS
- test_p256_sig_invalid: PASS
- test_p256_sig_by_another_key: PASS
- test_slh_sig_missing: PASS
- test_slh_sig_empty: PASS
- test_slh_sig_extra_concatenated: PASS
- test_slh_sig_malformed[ascii_garbage]: PASS
- test_slh_sig_malformed[all_zeros_29792]: PASS
- test_slh_sig_invalid: PASS
- test_slh_sig_by_another_key: PASS
- test_signatures_over_different_archives_p256_matches_slh_other: PASS
- test_signatures_over_different_archives_slh_matches_p256_other: PASS
- test_both_signatures_over_different_archive_than_presented: PASS
- test_slh_sig_29793_bytes[nul]: PASS
- test_slh_sig_29793_bytes[newline]: PASS
- test_slh_sig_truncated[29791]: PASS
- test_slh_sig_truncated[1024]: PASS
- test_rule_o_rejects_armored_that_gpgv_accepts: PASS
- test_rule_o_rejects_concatenated_that_gpgv_accepts: PASS
- test_rule_o_rejects_new_format_header_that_gpgv_accepts: PASS
- test_rule_o_rejects_non_minimal_length_that_gpgv_accepts: PASS
- test_p256_key_with_subkey: PASS
- test_p256_key_wrong_fingerprint: PASS
- test_p256_sig_and_key_both_other_wrong_fingerprint: PASS
- test_slh_key_wrong_fingerprint: PASS
- test_slh_sig_and_key_both_other_wrong_fingerprint: PASS
- test_slh_key_other_variant_shake_256s: PASS
- test_disagreeing_p256_fingerprints_stop: PASS
- test_disagreeing_slh_fingerprints_stop: PASS
- test_only_one_p256_channel_error: PASS
- test_only_one_slh_channel_error: PASS
- test_system_gpgv_248_refused: PASS
- test_out_existing_directory_refused: PASS (STEWARD EDIT preserved: exit 2 ERROR)
- test_out_on_success_matches_release_tool_unpack: PASS
- test_out_on_success_does_not_execute_install_sh: PASS
- test_substituted_release_tool_p256_only_refused_before_unpack_or_exec: PASS
- test_substituted_release_tool_slh_only_refused_before_unpack_or_exec: PASS
- test_release_1_candidate_single_signed_refused: PASS
- test_release_1_candidate_dual_signed_refused: PASS (now specified in Step 7a as REFUSED: RELEASE_SIG: exit 1)
- test_archive_replaced_during_gpgv_uses_private_copy: PASS
- test_archive_replaced_during_openssl_uses_private_copy: PASS

New r2 tests (Codex r1 concrete inputs + revised CLI/Step 2):
- test_custom_p256_signer_baseline_accepted: PASS
- test_p256_sig_88_00_refused_cleanly: PASS
- test_rule_o_rejects_non_shortest_subpacket_length_that_gpgv_accepts: PASS
- test_rule_o_rejects_wrong_hash_prefix_that_gpgv_accepts: PASS
- test_rule_o_rejects_duplicate_hashed_creation_time_subpacket: PASS
- test_rule_o_rejects_unknown_critical_hashed_subpacket[critical_type_27]: PASS
- test_rule_o_rejects_unknown_critical_hashed_subpacket[critical_type_100]: PASS
- test_p256_key_leading_trust_packet_refused: PASS
- test_archive_trailing_bytes_refused: PASS (Step 7a non-sig REFUSED: exit 1, both with and without --out)
- test_archive_part_header_nul_before_newline_refused: PASS (Step 7a non-sig REFUSED: exit 1)
- test_archive_empty_path_component_or_trailing_slash_refused[A//B]: PASS (Step 7a non-sig REFUSED: exit 1)
- test_archive_empty_path_component_or_trailing_slash_refused[A/]: PASS (Step 7a non-sig REFUSED: exit 1)
- test_archive_file_also_directory_refused: PASS (Step 7a non-sig REFUSED: exit 1, both with and without --out)
- test_manifest_nested_decoy_refused[codex_decoy]: PASS (Step 7a non-sig REFUSED: exit 1)
- test_manifest_nested_decoy_refused[full_keys_nested_release_1]: PASS (predicted non-sig REFUSED: exit 1 per spec order closed-object before release-1; ambiguity: if release-1 is checked before closed schema, could emit REFUSED: RELEASE_SIG:)
- test_manifest_nested_decoy_refused[full_keys_nested_non_null_successor]: PASS (Step 7a non-sig REFUSED: exit 1)
- test_manifest_release_01_refused: PASS (predicted non-sig REFUSED: exit 1 for non-canonical release string "01"; ambiguity: if treated numerically as release 1 before syntax check, could emit REFUSED: RELEASE_SIG:)
- test_disagreeing_p256_bootstrap_agrees_with_one_channel_stop[3 cases]: PASS (exit 3 STOP)
- test_disagreeing_slh_bootstrap_agrees_with_one_channel_stop[3 cases]: PASS (exit 3 STOP)
- test_missing_single_fingerprint_option_error[6 options]: PASS (exit 2 ERROR)
- test_duplicate_fingerprint_option_error[2 options]: PASS (exit 2 ERROR)
- test_malformed_fingerprint_error[5 cases]: PASS (exit 2 ERROR; note mild ambiguity on slh_with_spaces if spaces were tolerated for SLH-DSA despite spec saying "and spaces for the P-256 one")
- test_removed_gpgv_sha256_option_error: PASS (exit 2 ERROR)
- test_gpgv_244_failing_vectors_refused: PASS (exit 2 ERROR)
- test_out_dangling_symlink_refused: PASS (exit 2 ERROR, no ACCEPTED, target not created)
"""

from __future__ import annotations

import base64
import hashlib
import importlib.util
import json
import os
import shlex
import shutil
import subprocess
from dataclasses import dataclass
from pathlib import Path
from typing import Any

import pytest
from cryptography.hazmat.primitives import hashes
from cryptography.hazmat.primitives.asymmetric import ec, utils

HERE = Path(__file__).resolve().parents[1]
REPO = HERE.parent.parent
FIRST_ACCEPT = HERE / "release" / "first-accept.sh"
RELEASE_TOOL_PATH = HERE / "release" / "release_tool.py"
SYSTEM_GPGV = Path("/usr/bin/gpgv")

SLH_SIG_LEN = 29_792
SLH_ALG = "SLH-DSA-SHA2-256s"
SLH_SHAKE_ALG = "SLH-DSA-SHAKE-256s"


def _load_release_tool() -> Any:
    spec = importlib.util.spec_from_file_location("tessera_release_tool", RELEASE_TOOL_PATH)
    assert spec is not None and spec.loader is not None
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


release_tool = _load_release_tool()


# ---------------------------------------------------------------------------
# Environment / prerequisite checks
# ---------------------------------------------------------------------------


def _has_gpg_and_gpgv() -> bool:
    return bool(shutil.which("gpg") and shutil.which("gpgv"))


def _has_openssl_slhdsa() -> bool:
    openssl = shutil.which("openssl")
    if not openssl:
        return False
    res = subprocess.run(
        [openssl, "list", "-signature-algorithms"],
        capture_output=True,
        text=True,
    )
    return res.returncode == 0 and SLH_ALG in res.stdout and SLH_SHAKE_ALG in res.stdout


pytestmark = [
    pytest.mark.skipif(not _has_gpg_and_gpgv(), reason="gpg and gpgv are required"),
    pytest.mark.skipif(
        not _has_openssl_slhdsa(),
        reason=f"OpenSSL >= 3.5 with {SLH_ALG} and {SLH_SHAKE_ALG} support is required",
    ),
]


# ---------------------------------------------------------------------------
# Pure helper utilities (archive, OpenPGP packet encoding, tree diff)
# ---------------------------------------------------------------------------


def sha256_hex(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def jcs(obj: object) -> bytes:
    return json.dumps(obj, sort_keys=True, separators=(",", ":"), ensure_ascii=True).encode("ascii")


def parse_parts(data: bytes) -> dict[str, bytes]:
    parts: dict[str, bytes] = {}
    pos = 0
    while pos < len(data):
        nl = data.index(b"\n", pos)
        header = data[pos:nl].decode("ascii")
        tag, path, size_s = header.split(" ")
        assert tag == "tessera-v1-part"
        size = int(size_s)
        pos = nl + 1
        body = data[pos : pos + size]
        assert data[pos + size : pos + size + 1] == b"\n"
        pos += size + 1
        parts[path] = body
    return parts


def assemble_parts(parts: dict[str, bytes]) -> bytes:
    out = bytearray()
    for path in sorted(parts):
        body = parts[path]
        out += f"tessera-v1-part {path} {len(body)}\n".encode("ascii")
        out += body
        out += b"\n"
    return bytes(out)


def build_synthetic_v2_archive(
    base_v2_parts: dict[str, bytes],
    overrides: dict[str, bytes],
) -> bytes:
    """Modify selected parts of a real v2 archive and update RELEASE.json hashes."""
    new_parts = {k: v for k, v in base_v2_parts.items() if k != "RELEASE.json"}
    new_parts.update(overrides)
    manifest = json.loads(base_v2_parts["RELEASE.json"].decode("utf-8"))
    manifest["parts"] = {p: sha256_hex(b) for p, b in new_parts.items()}
    new_parts["RELEASE.json"] = jcs(manifest)
    return assemble_parts(new_parts)


def flip_bit(data: bytes, index: int) -> bytes:
    buf = bytearray(data)
    buf[index] ^= 0x01
    return bytes(buf)


def _crc24(data: bytes) -> int:
    crc = 0xB704CE
    for b in data:
        crc ^= b << 16
        for _ in range(8):
            crc <<= 1
            if crc & 0x1000000:
                crc ^= 0x1864CFB
    return crc & 0xFFFFFF


def armor_pgp_signature(raw_sig: bytes) -> bytes:
    b64 = base64.b64encode(raw_sig).decode("ascii")
    lines = [b64[i : i + 64] for i in range(0, len(b64), 64)]
    csum = base64.b64encode(_crc24(raw_sig).to_bytes(3, "big")).decode("ascii")
    body = "\n".join(lines)
    return (
        "-----BEGIN PGP SIGNATURE-----\n\n"
        f"{body}\n"
        f"={csum}\n"
        "-----END PGP SIGNATURE-----\n"
    ).encode("ascii")


def extract_old_sig_body(raw_sig: bytes) -> bytes:
    """Extract the body of a minimally encoded old-format signature packet."""
    assert len(raw_sig) >= 2 and raw_sig[0] == 0x88, f"Expected 0x88 header, got {raw_sig[:2]!r}"
    length = raw_sig[1]
    assert 2 + length == len(raw_sig)
    return raw_sig[2:]


def rewrap_new_format_packet(raw_sig: bytes) -> bytes:
    """Re-encode a signature packet with an RFC 4880 new-format header (tag 2 = 0xC2)."""
    body = extract_old_sig_body(raw_sig)
    assert len(body) < 192, f"Unexpectedly large P-256 signature body: {len(body)}"
    return bytes([0xC2, len(body)]) + body


def rewrap_non_minimal_old_length(raw_sig: bytes) -> bytes:
    """Re-encode an old-format signature packet with a non-minimal 2-byte length (0x89)."""
    body = extract_old_sig_body(raw_sig)
    assert len(body) <= 255
    return b"\x89" + len(body).to_bytes(2, "big") + body


def _encode_mpi(val: int) -> bytes:
    assert val > 0
    bits = val.bit_length()
    nbytes = (bits + 7) // 8
    return bits.to_bytes(2, "big") + val.to_bytes(nbytes, "big")


def _old_packet(tag: int, body: bytes) -> bytes:
    assert 0 <= tag < 16
    if len(body) <= 255:
        return bytes([0x80 | (tag << 2) | 0, len(body)]) + body
    if len(body) <= 65535:
        return bytes([0x80 | (tag << 2) | 1]) + len(body).to_bytes(2, "big") + body
    return bytes([0x80 | (tag << 2) | 2]) + len(body).to_bytes(4, "big") + body


def make_non_shortest_unhashed_subpacket_len(raw_sig: bytes) -> bytes:
    """Rewrite the first unhashed subpacket's 1-byte length (e.g. 09) as 5-byte FF 00 00 00 09."""
    body = extract_old_sig_body(raw_sig)
    hl = int.from_bytes(body[4:6], "big")
    ul_pos = 6 + hl
    ul = int.from_bytes(body[ul_pos : ul_pos + 2], "big")
    unhashed = body[ul_pos + 2 : ul_pos + 2 + ul]
    rest = body[ul_pos + 2 + ul :]
    assert unhashed and 1 <= unhashed[0] < 192, f"Expected 1-byte unhashed subpacket length, got {unhashed[:4]!r}"
    sub_len = unhashed[0]
    new_unhashed = b"\xff" + sub_len.to_bytes(4, "big") + unhashed[1:]
    new_body = body[:ul_pos] + (ul + 4).to_bytes(2, "big") + new_unhashed + rest
    return _old_packet(2, new_body)


def flip_sig_hash_prefix(raw_sig: bytes) -> bytes:
    """Flip the first stored hash-prefix octet of an old-format v4 signature packet."""
    body = extract_old_sig_body(raw_sig)
    hl = int.from_bytes(body[4:6], "big")
    ul = int.from_bytes(body[6 + hl : 8 + hl], "big")
    prefix_off = 6 + hl + 2 + ul
    buf = bytearray(body)
    buf[prefix_off] ^= 0x01
    return _old_packet(2, bytes(buf))


def run_gpgv(
    sig_path: Path, archive_path: Path, keyring_path: Path, homedir: Path
) -> subprocess.CompletedProcess[str]:
    return subprocess.run(
        [
            "gpgv",
            "--homedir",
            str(homedir),
            "--keyring",
            str(keyring_path),
            str(sig_path),
            str(archive_path),
        ],
        capture_output=True,
        text=True,
    )


def snapshot_tree(root: Path) -> tuple[set[str], dict[str, bytes]]:
    """Return (relative_dirs, {relative_file: bytes}) asserting no symlinks or special files."""
    dirs: set[str] = set()
    files: dict[str, bytes] = {}
    for dirpath, dirnames, filenames in os.walk(root):
        dp = Path(dirpath)
        for d in dirnames:
            full = dp / d
            assert not full.is_symlink(), f"Unexpected symlink directory: {full}"
            dirs.add(full.relative_to(root).as_posix())
        for f in filenames:
            full = dp / f
            assert not full.is_symlink(), f"Unexpected symlink file: {full}"
            assert full.is_file(), f"Non-regular file in tree: {full}"
            files[full.relative_to(root).as_posix()] = full.read_bytes()
    return dirs, files


# ---------------------------------------------------------------------------
# Key material & signed fixture dataclasses
# ---------------------------------------------------------------------------


@dataclass(frozen=True)
class P256Key:
    fpr: str
    pub_path: Path
    pub_armored_path: Path
    homedir: Path

    def sign(self, data_path: Path, out_sig_path: Path) -> Path:
        env = dict(os.environ, GNUPGHOME=str(self.homedir))
        subprocess.run(
            [
                "gpg",
                "--homedir",
                str(self.homedir),
                "--batch",
                "--no-tty",
                "--pinentry-mode",
                "loopback",
                "--passphrase",
                "",
                "--local-user",
                self.fpr + "!",
                "--digest-algo",
                "SHA256",
                "--detach-sign",
                "--output",
                str(out_sig_path),
                str(data_path),
            ],
            check=True,
            capture_output=True,
            env=env,
        )
        return out_sig_path


@dataclass(frozen=True)
class SlhDsaKey:
    alg: str
    fpr: str
    priv_pem_path: Path
    pub_der_path: Path

    def sign(self, data_path: Path, out_sig_path: Path) -> Path:
        subprocess.run(
            [
                "openssl",
                "pkeyutl",
                "-sign",
                "-rawin",
                "-inkey",
                str(self.priv_pem_path),
                "-in",
                str(data_path),
                "-out",
                str(out_sig_path),
            ],
            check=True,
            capture_output=True,
        )
        assert out_sig_path.stat().st_size == SLH_SIG_LEN
        return out_sig_path


@dataclass(frozen=True)
class SignedArchive:
    archive: Path
    sha256: str
    p256_sig: Path
    slh_sig: Path


@dataclass(frozen=True)
class CustomP256Key:
    """Pure-Python OpenPGP v4 ECDSA P-256 key that can sign arbitrary hashed subpacket areas."""

    fpr: str
    pub_path: Path
    priv_key: ec.EllipticCurvePrivateKey
    created: int

    def sign_bytes(
        self,
        data: bytes,
        *,
        extra_hashed: bytes = b"",
        unhashed: bytes | None = None,
    ) -> bytes:
        fpr_bytes = bytes.fromhex(self.fpr)
        hashed = (
            b"\x05\x02"
            + (self.created + 60).to_bytes(4, "big")
            + b"\x16\x21\x04"
            + fpr_bytes
            + extra_hashed
        )
        if unhashed is None:
            unhashed = b"\x09\x10" + fpr_bytes[-8:]
        sig_prefix = b"\x04\x00\x13\x08" + len(hashed).to_bytes(2, "big") + hashed
        digest = hashlib.sha256(
            data + sig_prefix + b"\x04\xff" + len(sig_prefix).to_bytes(4, "big")
        ).digest()
        der_sig = self.priv_key.sign(digest, ec.ECDSA(utils.Prehashed(hashes.SHA256())))
        r, s = utils.decode_dss_signature(der_sig)
        body = (
            sig_prefix
            + len(unhashed).to_bytes(2, "big")
            + unhashed
            + digest[:2]
            + _encode_mpi(r)
            + _encode_mpi(s)
        )
        return _old_packet(2, body)


def make_custom_p256_key(root: Path, created: int = 1765000000) -> CustomP256Key:
    priv = ec.generate_private_key(ec.SECP256R1())
    pub_nums = priv.public_key().public_numbers()
    point = b"\x04" + pub_nums.x.to_bytes(32, "big") + pub_nums.y.to_bytes(32, "big")
    point_mpi = _encode_mpi(int.from_bytes(point, "big"))
    pk_body = (
        b"\x04"
        + created.to_bytes(4, "big")
        + b"\x13\x08"
        + bytes.fromhex("2a8648ce3d030107")
        + point_mpi
    )
    fpr_bytes = hashlib.sha1(b"\x99" + len(pk_body).to_bytes(2, "big") + pk_body).digest()
    fpr = fpr_bytes.hex().upper()

    uid = b"THROWAWAY FirstAccept Custom P-256 <fa-custom@invalid>"
    cert_hashed = (
        b"\x05\x02"
        + created.to_bytes(4, "big")
        + b"\x16\x21\x04"
        + fpr_bytes
        + b"\x02\x1b\x03"
    )
    cert_unhashed = b"\x09\x10" + fpr_bytes[-8:]
    cert_prefix = b"\x04\x13\x13\x08" + len(cert_hashed).to_bytes(2, "big") + cert_hashed
    cert_digest = hashlib.sha256(
        b"\x99"
        + len(pk_body).to_bytes(2, "big")
        + pk_body
        + b"\xb4"
        + len(uid).to_bytes(4, "big")
        + uid
        + cert_prefix
        + b"\x04\xff"
        + len(cert_prefix).to_bytes(4, "big")
    ).digest()
    r, s = utils.decode_dss_signature(
        priv.sign(cert_digest, ec.ECDSA(utils.Prehashed(hashes.SHA256())))
    )
    cert_body = (
        cert_prefix
        + len(cert_unhashed).to_bytes(2, "big")
        + cert_unhashed
        + cert_digest[:2]
        + _encode_mpi(r)
        + _encode_mpi(s)
    )
    ring_bytes = _old_packet(6, pk_body) + _old_packet(13, uid) + _old_packet(2, cert_body)
    pub_path = root / f"p256-custom-{fpr}.pub.pgp"
    pub_path.write_bytes(ring_bytes)
    return CustomP256Key(fpr=fpr, pub_path=pub_path, priv_key=priv, created=created)


@dataclass(frozen=True)
class KeyMaterial:
    p256_prod: P256Key
    p256_other: P256Key
    p256_with_subkey: P256Key
    p256_custom: CustomP256Key
    slh_prod: SlhDsaKey
    slh_other: SlhDsaKey
    slh_shake: SlhDsaKey


@dataclass(frozen=True)
class FixtureSuite:
    keys: KeyMaterial
    v2_parts: dict[str, bytes]
    prod_v2: SignedArchive
    prod_v2_p256_other_sig: Path
    prod_v2_p256_subkey_sig: Path
    prod_v2_slh_other_sig: Path
    prod_v2_slh_shake_sig: Path
    prod_v2_alt: SignedArchive
    prod_v1: SignedArchive


# ---------------------------------------------------------------------------
# Subprocess invocation & output assertions
# ---------------------------------------------------------------------------


_DEFAULT: Any = object()


def run_first_accept(
    archive: Path,
    sig: Path,
    key: Path,
    slh_sig: Path,
    slh_key: Path,
    *,
    p256_orcid: str | None,
    p256_zenodo: str | None,
    p256_bootstrap: str | None,
    slh_orcid: str | None,
    slh_zenodo: str | None,
    slh_bootstrap: str | None,
    gpgv: Path | str | None = None,
    openssl: Path | str | None = None,
    out_dir: Path | None = None,
    extra_args: list[str] | None = None,
    env: dict[str, str] | None = None,
) -> subprocess.CompletedProcess[str]:
    cmd: list[str] = [
        str(FIRST_ACCEPT),
        "--archive",
        str(archive),
        "--sig",
        str(sig),
        "--key",
        str(key),
        "--slh-sig",
        str(slh_sig),
        "--slh-key",
        str(slh_key),
    ]
    for opt, val in (
        ("--p256-orcid", p256_orcid),
        ("--p256-zenodo", p256_zenodo),
        ("--p256-bootstrap", p256_bootstrap),
        ("--slh-orcid", slh_orcid),
        ("--slh-zenodo", slh_zenodo),
        ("--slh-bootstrap", slh_bootstrap),
    ):
        if val is not None:
            cmd += [opt, val]
    if gpgv is not None:
        cmd += ["--gpgv", str(gpgv)]
    if openssl is not None:
        cmd += ["--openssl", str(openssl)]
    if out_dir is not None:
        cmd += ["--out", str(out_dir)]
    if extra_args:
        cmd += extra_args
    return subprocess.run(cmd, capture_output=True, text=True, env=env)


def _run_prod_v2(
    suite: FixtureSuite,
    *,
    archive: Path | None = None,
    sig: Path | None = None,
    key: Path | None = None,
    slh_sig: Path | None = None,
    slh_key: Path | None = None,
    p256_all: str | None = None,
    slh_all: str | None = None,
    p256_orcid: str | None = _DEFAULT,
    p256_zenodo: str | None = _DEFAULT,
    p256_bootstrap: str | None = _DEFAULT,
    slh_orcid: str | None = _DEFAULT,
    slh_zenodo: str | None = _DEFAULT,
    slh_bootstrap: str | None = _DEFAULT,
    gpgv: Path | str | None = None,
    openssl: Path | str | None = None,
    out_dir: Path | None = None,
    extra_args: list[str] | None = None,
    env: dict[str, str] | None = None,
) -> subprocess.CompletedProcess[str]:
    p256_def = p256_all if p256_all is not None else suite.keys.p256_prod.fpr
    slh_def = slh_all if slh_all is not None else suite.keys.slh_prod.fpr
    return run_first_accept(
        archive if archive is not None else suite.prod_v2.archive,
        sig if sig is not None else suite.prod_v2.p256_sig,
        key if key is not None else suite.keys.p256_prod.pub_path,
        slh_sig if slh_sig is not None else suite.prod_v2.slh_sig,
        slh_key if slh_key is not None else suite.keys.slh_prod.pub_der_path,
        p256_orcid=p256_def if p256_orcid is _DEFAULT else p256_orcid,
        p256_zenodo=p256_def if p256_zenodo is _DEFAULT else p256_zenodo,
        p256_bootstrap=p256_def if p256_bootstrap is _DEFAULT else p256_bootstrap,
        slh_orcid=slh_def if slh_orcid is _DEFAULT else slh_orcid,
        slh_zenodo=slh_def if slh_zenodo is _DEFAULT else slh_zenodo,
        slh_bootstrap=slh_def if slh_bootstrap is _DEFAULT else slh_bootstrap,
        gpgv=gpgv,
        openssl=openssl,
        out_dir=out_dir,
        extra_args=extra_args,
        env=env,
    )


def assert_accepted(
    res: subprocess.CompletedProcess[str],
    expected_sha256: str,
    *,
    expect_unpacked: bool = False,
) -> None:
    assert res.returncode == 0, (
        f"Expected exit 0, got {res.returncode}\nstdout: {res.stdout!r}\nstderr: {res.stderr!r}"
    )
    lines = res.stdout.splitlines()
    assert lines, f"Expected stdout lines on exit 0, got empty stdout\nstderr: {res.stderr!r}"
    prefix = "archive SHA-256 (private copy): "
    assert lines[0].startswith(prefix), (
        f"Expected stdout first line to start with {prefix!r}, got {lines[0]!r}\nstdout: {res.stdout!r}"
    )
    printed_hash = lines[0][len(prefix) :].strip()
    assert printed_hash == expected_sha256, (
        f"Printed SHA-256 {printed_hash!r} != expected {expected_sha256!r}"
    )
    assert any(line.startswith("ACCEPTED:") for line in lines[1:]), (
        f"Expected an 'ACCEPTED:' line on stdout\nstdout: {res.stdout!r}\nstderr: {res.stderr!r}"
    )
    if expect_unpacked:
        assert any(line.startswith("UNPACKED into ") for line in lines[1:]), (
            f"Expected an 'UNPACKED into ' line on stdout\nstdout: {res.stdout!r}"
        )


def assert_refused_release_sig(
    res: subprocess.CompletedProcess[str],
    out_dir: Path | None = None,
) -> None:
    assert res.returncode == 1, (
        f"Expected exit 1, got {res.returncode}\nstdout: {res.stdout!r}\nstderr: {res.stderr!r}"
    )
    err_lines = res.stderr.splitlines()
    assert err_lines, f"Expected stderr line on exit 1\nstdout: {res.stdout!r}"
    assert err_lines[0].startswith("REFUSED: RELEASE_SIG:"), (
        f"Expected stderr first line to start with 'REFUSED: RELEASE_SIG:', got {err_lines[0]!r}\n"
        f"stderr: {res.stderr!r}\nstdout: {res.stdout!r}"
    )
    assert not any(line.startswith("ACCEPTED") for line in res.stdout.splitlines()), (
        f"Unexpected ACCEPTED on refusal\nstdout: {res.stdout!r}"
    )
    if out_dir is not None:
        assert not out_dir.exists(), f"--out directory {out_dir} must not be created on refusal"


def assert_refused_non_sig(
    res: subprocess.CompletedProcess[str],
    out_dir: Path | None = None,
) -> None:
    assert res.returncode == 1, (
        f"Expected exit 1, got {res.returncode}\nstdout: {res.stdout!r}\nstderr: {res.stderr!r}"
    )
    err_lines = res.stderr.splitlines()
    assert err_lines, f"Expected stderr line on exit 1\nstdout: {res.stdout!r}"
    assert err_lines[0].startswith("REFUSED:"), (
        f"Expected stderr first line to start with 'REFUSED:', got {err_lines[0]!r}\nstderr: {res.stderr!r}"
    )
    assert not err_lines[0].startswith("REFUSED: RELEASE_SIG:"), (
        f"Expected refusal without RELEASE_SIG prefix, got {err_lines[0]!r}"
    )
    assert not any(line.startswith("ACCEPTED") for line in res.stdout.splitlines()), (
        f"Unexpected ACCEPTED on refusal\nstdout: {res.stdout!r}"
    )
    if out_dir is not None:
        assert not out_dir.exists(), f"--out directory {out_dir} must not be created on refusal"


def assert_error(
    res: subprocess.CompletedProcess[str],
    out_dir: Path | None = None,
) -> None:
    assert res.returncode == 2, (
        f"Expected exit 2, got {res.returncode}\nstdout: {res.stdout!r}\nstderr: {res.stderr!r}"
    )
    err_lines = res.stderr.splitlines()
    assert err_lines, f"Expected stderr line on exit 2\nstdout: {res.stdout!r}"
    assert err_lines[0].startswith("ERROR:"), (
        f"Expected stderr first line to start with 'ERROR:', got {err_lines[0]!r}\nstderr: {res.stderr!r}"
    )
    assert not any(line.startswith("ACCEPTED") for line in res.stdout.splitlines()), (
        f"Unexpected ACCEPTED on error\nstdout: {res.stdout!r}"
    )
    if out_dir is not None:
        assert not out_dir.exists(), f"--out directory {out_dir} must not be created on error"


def assert_stop(
    res: subprocess.CompletedProcess[str],
    out_dir: Path | None = None,
) -> None:
    assert res.returncode == 3, (
        f"Expected exit 3, got {res.returncode}\nstdout: {res.stdout!r}\nstderr: {res.stderr!r}"
    )
    err_lines = res.stderr.splitlines()
    assert err_lines, f"Expected stderr line on exit 3\nstdout: {res.stdout!r}"
    assert err_lines[0].startswith("STOP:"), (
        f"Expected stderr first line to start with 'STOP:', got {err_lines[0]!r}\nstderr: {res.stderr!r}"
    )
    assert not any(line.startswith("ACCEPTED") for line in res.stdout.splitlines()), (
        f"Unexpected ACCEPTED on STOP\nstdout: {res.stdout!r}"
    )
    if out_dir is not None:
        assert not out_dir.exists(), f"--out directory {out_dir} must not be created on STOP"


# ---------------------------------------------------------------------------
# Session-scoped fixtures (throwaway keys and real built archives)
# ---------------------------------------------------------------------------


@pytest.fixture(scope="session")
def keys(tmp_path_factory: pytest.TempPathFactory) -> KeyMaterial:
    root = tmp_path_factory.mktemp("first_accept_keys")

    gnupghome = root / "gnupg"
    gnupghome.mkdir(mode=0o700)
    env = dict(os.environ, GNUPGHOME=str(gnupghome))
    gpg_base = [
        "gpg",
        "--homedir",
        str(gnupghome),
        "--batch",
        "--no-tty",
        "--pinentry-mode",
        "loopback",
        "--passphrase",
        "",
    ]

    def make_p256(label: str, uid: str, *, add_subkey: bool = False) -> P256Key:
        subprocess.run(
            gpg_base + ["--quick-generate-key", uid, "nistp256", "sign", "never"],
            check=True,
            capture_output=True,
            env=env,
        )
        out = subprocess.run(
            gpg_base + ["--with-colons", "--fingerprint", "--list-keys", uid],
            check=True,
            capture_output=True,
            text=True,
            env=env,
        ).stdout
        fprs = [line.split(":")[9] for line in out.splitlines() if line.startswith("fpr:")]
        assert len(fprs) == 1
        fpr = fprs[0]

        if add_subkey:
            subprocess.run(
                gpg_base + ["--quick-add-key", fpr, "nistp256", "sign", "never"],
                check=True,
                capture_output=True,
                env=env,
            )
            out_sub = subprocess.run(
                gpg_base + ["--with-colons", "--fingerprint", "--list-keys", uid],
                check=True,
                capture_output=True,
                text=True,
                env=env,
            ).stdout
            fprs_sub = [line.split(":")[9] for line in out_sub.splitlines() if line.startswith("fpr:")]
            assert len(fprs_sub) == 2

        pub_bytes = subprocess.run(
            gpg_base + ["--export", fpr],
            check=True,
            capture_output=True,
            env=env,
        ).stdout
        assert pub_bytes
        pub_path = root / f"p256-{label}-{fpr}.pub.pgp"
        pub_path.write_bytes(pub_bytes)

        pub_armored = subprocess.run(
            gpg_base + ["--armor", "--export", fpr],
            check=True,
            capture_output=True,
            env=env,
        ).stdout
        assert pub_armored.startswith(b"-----BEGIN PGP PUBLIC KEY BLOCK-----")
        pub_armored_path = root / f"p256-{label}-{fpr}.pub.asc"
        pub_armored_path.write_bytes(pub_armored)

        return P256Key(
            fpr=fpr,
            pub_path=pub_path,
            pub_armored_path=pub_armored_path,
            homedir=gnupghome,
        )

    p256_prod = make_p256("prod", "THROWAWAY FirstAccept P-256 prod <fa-prod@invalid>")
    p256_other = make_p256("other", "THROWAWAY FirstAccept P-256 other <fa-other@invalid>")
    p256_with_subkey = make_p256(
        "subkey",
        "THROWAWAY FirstAccept P-256 subkey <fa-subkey@invalid>",
        add_subkey=True,
    )

    def make_slh(label: str, alg: str) -> SlhDsaKey:
        priv_pem = root / f"slh-{label}.priv.pem"
        tmp_der = root / f"slh-{label}.pub.der"
        subprocess.run(
            ["openssl", "genpkey", "-algorithm", alg, "-out", str(priv_pem)],
            check=True,
            capture_output=True,
        )
        subprocess.run(
            ["openssl", "pkey", "-in", str(priv_pem), "-pubout", "-outform", "DER", "-out", str(tmp_der)],
            check=True,
            capture_output=True,
        )
        der_bytes = tmp_der.read_bytes()
        assert der_bytes
        fpr = sha256_hex(der_bytes)
        assert len(fpr) == 64 and fpr == fpr.lower()
        pub_der = root / f"release-slhdsa-{label}-{fpr}.pub.der"
        tmp_der.rename(pub_der)
        return SlhDsaKey(alg=alg, fpr=fpr, priv_pem_path=priv_pem, pub_der_path=pub_der)

    p256_custom = make_custom_p256_key(root)
    slh_prod = make_slh("prod", SLH_ALG)
    slh_other = make_slh("other", SLH_ALG)
    slh_shake = make_slh("shake", SLH_SHAKE_ALG)

    yield KeyMaterial(
        p256_prod=p256_prod,
        p256_other=p256_other,
        p256_with_subkey=p256_with_subkey,
        p256_custom=p256_custom,
        slh_prod=slh_prod,
        slh_other=slh_other,
        slh_shake=slh_shake,
    )

    subprocess.run(
        ["gpgconf", "--homedir", str(gnupghome), "--kill", "all"],
        check=False,
        capture_output=True,
    )


@pytest.fixture(scope="session")
def suite(tmp_path_factory: pytest.TempPathFactory, keys: KeyMaterial) -> FixtureSuite:
    root = tmp_path_factory.mktemp("first_accept_archives")

    v2_name, v2_bytes = release_tool.build(str(REPO), "HEAD", "PRODUCTION", "2")
    assert v2_name == "tessera-verifier-v1-2.parts"
    v2_parts = parse_parts(v2_bytes)

    def make_signed(name: str, data: bytes) -> SignedArchive:
        arch = root / name
        arch.write_bytes(data)
        p256_sig = keys.p256_prod.sign(arch, root / f"{name}.sig")
        slh_sig = keys.slh_prod.sign(arch, root / f"{name}.slhdsa.sig")
        return SignedArchive(archive=arch, sha256=sha256_hex(data), p256_sig=p256_sig, slh_sig=slh_sig)

    prod_v2 = make_signed(v2_name, v2_bytes)
    prod_v2_p256_other_sig = keys.p256_other.sign(prod_v2.archive, root / "v2.p256_other.sig")
    prod_v2_p256_subkey_sig = keys.p256_with_subkey.sign(prod_v2.archive, root / "v2.p256_subkey.sig")
    prod_v2_slh_other_sig = keys.slh_other.sign(prod_v2.archive, root / "v2.slh_other.sig")
    prod_v2_slh_shake_sig = keys.slh_shake.sign(prod_v2.archive, root / "v2.slh_shake.sig")

    alt_bytes = build_synthetic_v2_archive(
        v2_parts,
        {"service/verifier/README.md": v2_parts["service/verifier/README.md"] + b"\n# alternate v2\n"},
    )
    assert alt_bytes != v2_bytes
    prod_v2_alt = make_signed("tessera-verifier-v1-2-alt.parts", alt_bytes)

    v1_name, v1_bytes = release_tool.build(str(REPO), "HEAD", "PRODUCTION", "1")
    prod_v1 = make_signed(v1_name, v1_bytes)

    return FixtureSuite(
        keys=keys,
        v2_parts=v2_parts,
        prod_v2=prod_v2,
        prod_v2_p256_other_sig=prod_v2_p256_other_sig,
        prod_v2_p256_subkey_sig=prod_v2_p256_subkey_sig,
        prod_v2_slh_other_sig=prod_v2_slh_other_sig,
        prod_v2_slh_shake_sig=prod_v2_slh_shake_sig,
        prod_v2_alt=prod_v2_alt,
        prod_v1=prod_v1,
    )


# ---------------------------------------------------------------------------
# 1. Valid dual-signature acceptance
# ---------------------------------------------------------------------------


def test_both_signatures_valid(suite: FixtureSuite) -> None:
    res = _run_prod_v2(suite)
    assert_accepted(res, suite.prod_v2.sha256)


def test_both_signatures_valid_armored_p256_key(suite: FixtureSuite) -> None:
    res = _run_prod_v2(suite, key=suite.keys.p256_prod.pub_armored_path)
    assert_accepted(res, suite.prod_v2.sha256)


def test_both_signatures_valid_p256_fp_case_and_spaces(suite: FixtureSuite) -> None:
    fpr = suite.keys.p256_prod.fpr
    slh_fpr = suite.keys.slh_prod.fpr
    spaced_lower = " ".join(fpr.lower()[i : i + 4] for i in range(0, len(fpr), 4))
    spaced_upper = " ".join(fpr.upper()[i : i + 8] for i in range(0, len(fpr), 8))
    res = _run_prod_v2(
        suite,
        p256_orcid=fpr.upper(),
        p256_zenodo=spaced_lower,
        p256_bootstrap=spaced_upper,
        slh_orcid=slh_fpr.upper(),
        slh_zenodo=slh_fpr.lower(),
        slh_bootstrap=slh_fpr.upper(),
    )
    assert_accepted(res, suite.prod_v2.sha256)


def test_custom_p256_signer_baseline_accepted(suite: FixtureSuite, tmp_path: Path) -> None:
    """Precondition sanity check: CustomP256Key's normal signature is accepted by gpgv and first-accept.sh."""
    custom = suite.keys.p256_custom
    sig_path = tmp_path / "custom-baseline.sig"
    sig_path.write_bytes(custom.sign_bytes(suite.prod_v2.archive.read_bytes()))
    _assert_gpgv_accepts(sig_path, suite.prod_v2.archive, custom.pub_path, tmp_path)

    res = _run_prod_v2(
        suite,
        sig=sig_path,
        key=custom.pub_path,
        p256_all=custom.fpr,
    )
    assert_accepted(res, suite.prod_v2.sha256)


# ---------------------------------------------------------------------------
# 2. P-256 signature failures (missing, empty, extra, malformed, invalid, other key)
# ---------------------------------------------------------------------------


def test_p256_sig_missing(suite: FixtureSuite, tmp_path: Path) -> None:
    out_dir = tmp_path / "out"
    res = _run_prod_v2(suite, sig=tmp_path / "nonexistent.sig", out_dir=out_dir)
    assert_refused_release_sig(res, out_dir)


def test_p256_sig_empty(suite: FixtureSuite, tmp_path: Path) -> None:
    empty = tmp_path / "empty.sig"
    empty.write_bytes(b"")
    out_dir = tmp_path / "out"
    res = _run_prod_v2(suite, sig=empty, out_dir=out_dir)
    assert_refused_release_sig(res, out_dir)


def test_p256_sig_extra_concatenated(suite: FixtureSuite, tmp_path: Path) -> None:
    raw = suite.prod_v2.p256_sig.read_bytes()
    doubled = tmp_path / "doubled.sig"
    doubled.write_bytes(raw + raw)
    out_dir = tmp_path / "out"
    res = _run_prod_v2(suite, sig=doubled, out_dir=out_dir)
    assert_refused_release_sig(res, out_dir)


@pytest.mark.parametrize("kind", ["garbage", "truncated"])
def test_p256_sig_malformed(suite: FixtureSuite, tmp_path: Path, kind: str) -> None:
    bad = tmp_path / f"malformed-{kind}.sig"
    if kind == "garbage":
        bad.write_bytes(b"not an openpgp signature packet\x00\xff\xfe")
    else:
        raw = suite.prod_v2.p256_sig.read_bytes()
        bad.write_bytes(raw[: len(raw) // 2])
    out_dir = tmp_path / "out"
    res = _run_prod_v2(suite, sig=bad, out_dir=out_dir)
    assert_refused_release_sig(res, out_dir)


def test_p256_sig_88_00_refused_cleanly(suite: FixtureSuite, tmp_path: Path) -> None:
    """Codex r1: signature bytes 88 00 must refuse cleanly with REFUSED: RELEASE_SIG:, not an unbound variable."""
    bad = tmp_path / "sig_88_00.sig"
    bad.write_bytes(b"\x88\x00")
    out_dir = tmp_path / "out"
    res = _run_prod_v2(suite, sig=bad, out_dir=out_dir)
    assert_refused_release_sig(res, out_dir)
    assert "unbound variable" not in res.stderr.lower(), res.stderr


def test_p256_sig_invalid(suite: FixtureSuite, tmp_path: Path) -> None:
    raw = suite.prod_v2.p256_sig.read_bytes()
    corrupted = tmp_path / "corrupted.sig"
    corrupted.write_bytes(flip_bit(raw, len(raw) - 1))
    out_dir = tmp_path / "out"
    res = _run_prod_v2(suite, sig=corrupted, out_dir=out_dir)
    assert_refused_release_sig(res, out_dir)


def test_p256_sig_by_another_key(suite: FixtureSuite, tmp_path: Path) -> None:
    out_dir = tmp_path / "out"
    res = _run_prod_v2(suite, sig=suite.prod_v2_p256_other_sig, out_dir=out_dir)
    assert_refused_release_sig(res, out_dir)


# ---------------------------------------------------------------------------
# 3. SLH-DSA signature failures (missing, empty, extra, malformed, invalid, other key)
# ---------------------------------------------------------------------------


def test_slh_sig_missing(suite: FixtureSuite, tmp_path: Path) -> None:
    out_dir = tmp_path / "out"
    res = _run_prod_v2(suite, slh_sig=tmp_path / "nonexistent.slhdsa.sig", out_dir=out_dir)
    assert_refused_release_sig(res, out_dir)


def test_slh_sig_empty(suite: FixtureSuite, tmp_path: Path) -> None:
    empty = tmp_path / "empty.slhdsa.sig"
    empty.write_bytes(b"")
    out_dir = tmp_path / "out"
    res = _run_prod_v2(suite, slh_sig=empty, out_dir=out_dir)
    assert_refused_release_sig(res, out_dir)


def test_slh_sig_extra_concatenated(suite: FixtureSuite, tmp_path: Path) -> None:
    raw = suite.prod_v2.slh_sig.read_bytes()
    doubled = tmp_path / "doubled.slhdsa.sig"
    doubled.write_bytes(raw + raw)
    assert doubled.stat().st_size == 2 * SLH_SIG_LEN
    out_dir = tmp_path / "out"
    res = _run_prod_v2(suite, slh_sig=doubled, out_dir=out_dir)
    assert_refused_release_sig(res, out_dir)


@pytest.mark.parametrize("kind", ["ascii_garbage", "all_zeros_29792"])
def test_slh_sig_malformed(suite: FixtureSuite, tmp_path: Path, kind: str) -> None:
    bad = tmp_path / f"malformed-{kind}.slhdsa.sig"
    if kind == "ascii_garbage":
        bad.write_bytes(b"-----BEGIN SLH-DSA SIGNATURE-----\nnot-raw-bytes\n")
    else:
        bad.write_bytes(b"\x00" * SLH_SIG_LEN)
    out_dir = tmp_path / "out"
    res = _run_prod_v2(suite, slh_sig=bad, out_dir=out_dir)
    assert_refused_release_sig(res, out_dir)


def test_slh_sig_invalid(suite: FixtureSuite, tmp_path: Path) -> None:
    raw = suite.prod_v2.slh_sig.read_bytes()
    corrupted = tmp_path / "corrupted.slhdsa.sig"
    corrupted.write_bytes(flip_bit(raw, SLH_SIG_LEN // 2))
    assert corrupted.stat().st_size == SLH_SIG_LEN
    out_dir = tmp_path / "out"
    res = _run_prod_v2(suite, slh_sig=corrupted, out_dir=out_dir)
    assert_refused_release_sig(res, out_dir)


def test_slh_sig_by_another_key(suite: FixtureSuite, tmp_path: Path) -> None:
    out_dir = tmp_path / "out"
    res = _run_prod_v2(suite, slh_sig=suite.prod_v2_slh_other_sig, out_dir=out_dir)
    assert_refused_release_sig(res, out_dir)


# ---------------------------------------------------------------------------
# 4. Cross-archive mismatch (two signatures over different archives)
# ---------------------------------------------------------------------------


def test_signatures_over_different_archives_p256_matches_slh_other(
    suite: FixtureSuite, tmp_path: Path
) -> None:
    out_dir = tmp_path / "out"
    res = _run_prod_v2(
        suite,
        archive=suite.prod_v2.archive,
        sig=suite.prod_v2.p256_sig,
        slh_sig=suite.prod_v2_alt.slh_sig,
        out_dir=out_dir,
    )
    assert_refused_release_sig(res, out_dir)


def test_signatures_over_different_archives_slh_matches_p256_other(
    suite: FixtureSuite, tmp_path: Path
) -> None:
    out_dir = tmp_path / "out"
    res = _run_prod_v2(
        suite,
        archive=suite.prod_v2.archive,
        sig=suite.prod_v2_alt.p256_sig,
        slh_sig=suite.prod_v2.slh_sig,
        out_dir=out_dir,
    )
    assert_refused_release_sig(res, out_dir)


def test_both_signatures_over_different_archive_than_presented(
    suite: FixtureSuite, tmp_path: Path
) -> None:
    out_dir = tmp_path / "out"
    res = _run_prod_v2(
        suite,
        archive=suite.prod_v2.archive,
        sig=suite.prod_v2_alt.p256_sig,
        slh_sig=suite.prod_v2_alt.slh_sig,
        out_dir=out_dir,
    )
    assert_refused_release_sig(res, out_dir)


# ---------------------------------------------------------------------------
# 5. SLH-DSA exact length (29,793 bytes and truncated)
# ---------------------------------------------------------------------------


@pytest.mark.parametrize("extra_byte", [b"\x00", b"\n"], ids=["nul", "newline"])
def test_slh_sig_29793_bytes(suite: FixtureSuite, tmp_path: Path, extra_byte: bytes) -> None:
    raw = suite.prod_v2.slh_sig.read_bytes()
    long_sig = tmp_path / "long-29793.slhdsa.sig"
    long_sig.write_bytes(raw + extra_byte)
    assert long_sig.stat().st_size == SLH_SIG_LEN + 1
    out_dir = tmp_path / "out"
    res = _run_prod_v2(suite, slh_sig=long_sig, out_dir=out_dir)
    assert_refused_release_sig(res, out_dir)


@pytest.mark.parametrize("length", [SLH_SIG_LEN - 1, 1024], ids=["29791", "1024"])
def test_slh_sig_truncated(suite: FixtureSuite, tmp_path: Path, length: int) -> None:
    raw = suite.prod_v2.slh_sig.read_bytes()
    trunc = tmp_path / f"trunc-{length}.slhdsa.sig"
    trunc.write_bytes(raw[:length])
    assert trunc.stat().st_size == length
    out_dir = tmp_path / "out"
    res = _run_prod_v2(suite, slh_sig=trunc, out_dir=out_dir)
    assert_refused_release_sig(res, out_dir)


# ---------------------------------------------------------------------------
# 6. Rule O rejects signatures that upstream gpgv 2.4.4 accepts
# ---------------------------------------------------------------------------


def _assert_gpgv_accepts(sig_path: Path, archive_path: Path, key_path: Path, tmp_path: Path) -> None:
    gpgv_home = tmp_path / "gpgv_check_home"
    gpgv_home.mkdir(mode=0o700, exist_ok=True)
    gv = run_gpgv(sig_path, archive_path, key_path, gpgv_home)
    assert gv.returncode == 0, f"Precondition failed: gpgv did not accept {sig_path.name}:\n{gv.stderr}"


def test_rule_o_rejects_armored_that_gpgv_accepts(suite: FixtureSuite, tmp_path: Path) -> None:
    armored = tmp_path / "armored.sig.asc"
    armored.write_bytes(armor_pgp_signature(suite.prod_v2.p256_sig.read_bytes()))
    _assert_gpgv_accepts(armored, suite.prod_v2.archive, suite.keys.p256_prod.pub_path, tmp_path)

    out_dir = tmp_path / "out"
    res = _run_prod_v2(suite, sig=armored, out_dir=out_dir)
    assert_refused_release_sig(res, out_dir)


def test_rule_o_rejects_concatenated_that_gpgv_accepts(suite: FixtureSuite, tmp_path: Path) -> None:
    raw = suite.prod_v2.p256_sig.read_bytes()
    doubled = tmp_path / "doubled.sig"
    doubled.write_bytes(raw + raw)
    _assert_gpgv_accepts(doubled, suite.prod_v2.archive, suite.keys.p256_prod.pub_path, tmp_path)

    out_dir = tmp_path / "out"
    res = _run_prod_v2(suite, sig=doubled, out_dir=out_dir)
    assert_refused_release_sig(res, out_dir)


def test_rule_o_rejects_new_format_header_that_gpgv_accepts(suite: FixtureSuite, tmp_path: Path) -> None:
    raw = suite.prod_v2.p256_sig.read_bytes()
    new_fmt = tmp_path / "new_format.sig"
    new_fmt.write_bytes(rewrap_new_format_packet(raw))
    _assert_gpgv_accepts(new_fmt, suite.prod_v2.archive, suite.keys.p256_prod.pub_path, tmp_path)

    out_dir = tmp_path / "out"
    res = _run_prod_v2(suite, sig=new_fmt, out_dir=out_dir)
    assert_refused_release_sig(res, out_dir)


def test_rule_o_rejects_non_minimal_length_that_gpgv_accepts(suite: FixtureSuite, tmp_path: Path) -> None:
    raw = suite.prod_v2.p256_sig.read_bytes()
    non_min = tmp_path / "non_minimal_len.sig"
    non_min.write_bytes(rewrap_non_minimal_old_length(raw))
    _assert_gpgv_accepts(non_min, suite.prod_v2.archive, suite.keys.p256_prod.pub_path, tmp_path)

    out_dir = tmp_path / "out"
    res = _run_prod_v2(suite, sig=non_min, out_dir=out_dir)
    assert_refused_release_sig(res, out_dir)


def test_rule_o_rejects_non_shortest_subpacket_length_that_gpgv_accepts(
    suite: FixtureSuite, tmp_path: Path
) -> None:
    """Codex r1: unhashed issuer-ID length 09 rewritten as FF 00 00 00 09 (outer lengths +4)."""
    raw = suite.prod_v2.p256_sig.read_bytes()
    bad_sublen = tmp_path / "non_shortest_subpkt_len.sig"
    bad_sublen.write_bytes(make_non_shortest_unhashed_subpacket_len(raw))
    _assert_gpgv_accepts(bad_sublen, suite.prod_v2.archive, suite.keys.p256_prod.pub_path, tmp_path)

    out_dir = tmp_path / "out"
    res = _run_prod_v2(suite, sig=bad_sublen, out_dir=out_dir)
    assert_refused_release_sig(res, out_dir)


def test_rule_o_rejects_wrong_hash_prefix_that_gpgv_accepts(
    suite: FixtureSuite, tmp_path: Path
) -> None:
    """Codex r1: first stored hash-prefix octet flipped; gpgv still accepts, Rule O must refuse."""
    raw = suite.prod_v2.p256_sig.read_bytes()
    bad_prefix = tmp_path / "wrong_hash_prefix.sig"
    bad_prefix.write_bytes(flip_sig_hash_prefix(raw))
    _assert_gpgv_accepts(bad_prefix, suite.prod_v2.archive, suite.keys.p256_prod.pub_path, tmp_path)

    out_dir = tmp_path / "out"
    res = _run_prod_v2(suite, sig=bad_prefix, out_dir=out_dir)
    assert_refused_release_sig(res, out_dir)


def test_rule_o_rejects_duplicate_hashed_creation_time_subpacket(
    suite: FixtureSuite, tmp_path: Path
) -> None:
    """Codex r1: second hashed creation-time subpacket (02 02 01) validly signed."""
    custom = suite.keys.p256_custom
    sig_path = tmp_path / "dup_creation_time.sig"
    sig_path.write_bytes(
        custom.sign_bytes(suite.prod_v2.archive.read_bytes(), extra_hashed=b"\x02\x02\x01")
    )

    out_dir = tmp_path / "out"
    res = _run_prod_v2(
        suite,
        sig=sig_path,
        key=custom.pub_path,
        p256_all=custom.fpr,
        out_dir=out_dir,
    )
    assert_refused_release_sig(res, out_dir)


@pytest.mark.parametrize(
    "extra_subpkt",
    [b"\x02\x9b\x02", b"\x02\xe4\x00"],
    ids=["critical_type_27", "critical_type_100"],
)
def test_rule_o_rejects_unknown_critical_hashed_subpacket(
    suite: FixtureSuite, tmp_path: Path, extra_subpkt: bytes
) -> None:
    """Codex r1: unknown critical hashed subpacket (type 27 key-flags critical, and unassigned type 100 critical)."""
    custom = suite.keys.p256_custom
    sig_path = tmp_path / "unknown_critical_subpkt.sig"
    sig_path.write_bytes(
        custom.sign_bytes(suite.prod_v2.archive.read_bytes(), extra_hashed=extra_subpkt)
    )

    out_dir = tmp_path / "out"
    res = _run_prod_v2(
        suite,
        sig=sig_path,
        key=custom.pub_path,
        p256_all=custom.fpr,
        out_dir=out_dir,
    )
    assert_refused_release_sig(res, out_dir)


# ---------------------------------------------------------------------------
# 7. Key file checks (subkey, wrong fingerprint, wrong SLH-DSA variant)
# ---------------------------------------------------------------------------


def test_p256_key_with_subkey(suite: FixtureSuite, tmp_path: Path) -> None:
    subkey = suite.keys.p256_with_subkey
    out_dir = tmp_path / "out"
    res = _run_prod_v2(
        suite,
        sig=suite.prod_v2_p256_subkey_sig,
        key=subkey.pub_path,
        p256_all=subkey.fpr,
        out_dir=out_dir,
    )
    assert_refused_release_sig(res, out_dir)


def test_p256_key_leading_trust_packet_refused(suite: FixtureSuite, tmp_path: Path) -> None:
    """Codex r1: tag-12 trust packet (B0 02 00 00) prepended before primary key must be refused."""
    bad_key = tmp_path / "leading-trust-packet.pub.pgp"
    bad_key.write_bytes(b"\xb0\x02\x00\x00" + suite.keys.p256_prod.pub_path.read_bytes())
    _assert_gpgv_accepts(suite.prod_v2.p256_sig, suite.prod_v2.archive, bad_key, tmp_path)

    out_dir = tmp_path / "out"
    res = _run_prod_v2(suite, key=bad_key, out_dir=out_dir)
    assert_refused_release_sig(res, out_dir)


def test_p256_key_wrong_fingerprint(suite: FixtureSuite, tmp_path: Path) -> None:
    out_dir = tmp_path / "out"
    res = _run_prod_v2(
        suite,
        key=suite.keys.p256_other.pub_path,
        p256_all=suite.keys.p256_prod.fpr,
        out_dir=out_dir,
    )
    assert_refused_release_sig(res, out_dir)


def test_p256_sig_and_key_both_other_wrong_fingerprint(suite: FixtureSuite, tmp_path: Path) -> None:
    out_dir = tmp_path / "out"
    res = _run_prod_v2(
        suite,
        sig=suite.prod_v2_p256_other_sig,
        key=suite.keys.p256_other.pub_path,
        p256_all=suite.keys.p256_prod.fpr,
        out_dir=out_dir,
    )
    assert_refused_release_sig(res, out_dir)


def test_slh_key_wrong_fingerprint(suite: FixtureSuite, tmp_path: Path) -> None:
    out_dir = tmp_path / "out"
    res = _run_prod_v2(
        suite,
        slh_key=suite.keys.slh_prod.pub_der_path,
        slh_all=suite.keys.slh_other.fpr,
        out_dir=out_dir,
    )
    assert_refused_release_sig(res, out_dir)


def test_slh_sig_and_key_both_other_wrong_fingerprint(suite: FixtureSuite, tmp_path: Path) -> None:
    out_dir = tmp_path / "out"
    res = _run_prod_v2(
        suite,
        slh_sig=suite.prod_v2_slh_other_sig,
        slh_key=suite.keys.slh_other.pub_der_path,
        slh_all=suite.keys.slh_prod.fpr,
        out_dir=out_dir,
    )
    assert_refused_release_sig(res, out_dir)


def test_slh_key_other_variant_shake_256s(suite: FixtureSuite, tmp_path: Path) -> None:
    shake = suite.keys.slh_shake
    # Precondition: SLH-DSA-SHAKE-256s produces a 29,792-byte signature that OpenSSL verifies.
    assert suite.prod_v2_slh_shake_sig.stat().st_size == SLH_SIG_LEN
    verify_res = subprocess.run(
        [
            "openssl",
            "pkeyutl",
            "-verify",
            "-pubin",
            "-keyform",
            "DER",
            "-inkey",
            str(shake.pub_der_path),
            "-rawin",
            "-in",
            str(suite.prod_v2.archive),
            "-sigfile",
            str(suite.prod_v2_slh_shake_sig),
        ],
        capture_output=True,
        text=True,
    )
    assert verify_res.returncode == 0 and "Signature Verified Successfully" in verify_res.stdout

    # Procedure Step 7 requires SLH-DSA-SHA2-256s specifically, even under a matching fingerprint.
    out_dir = tmp_path / "out"
    res = _run_prod_v2(
        suite,
        slh_sig=suite.prod_v2_slh_shake_sig,
        slh_key=shake.pub_der_path,
        slh_all=shake.fpr,
        out_dir=out_dir,
    )
    assert_refused_release_sig(res, out_dir)


# ---------------------------------------------------------------------------
# 8. Channel disagreement (STOP, exit 3) & CLI / tool checks (ERROR, exit 2)
# ---------------------------------------------------------------------------


def test_disagreeing_p256_fingerprints_stop(suite: FixtureSuite, tmp_path: Path) -> None:
    out_dir = tmp_path / "should_not_unpack"
    res = _run_prod_v2(
        suite,
        p256_orcid=suite.keys.p256_prod.fpr,
        p256_zenodo=suite.keys.p256_other.fpr,
        p256_bootstrap=suite.keys.p256_with_subkey.fpr,
        out_dir=out_dir,
    )
    assert_stop(res, out_dir)


def test_disagreeing_slh_fingerprints_stop(suite: FixtureSuite, tmp_path: Path) -> None:
    out_dir = tmp_path / "should_not_unpack"
    res = _run_prod_v2(
        suite,
        slh_orcid=suite.keys.slh_prod.fpr,
        slh_zenodo=suite.keys.slh_other.fpr,
        slh_bootstrap=suite.keys.slh_shake.fpr,
        out_dir=out_dir,
    )
    assert_stop(res, out_dir)


@pytest.mark.parametrize(
    "differing_channel",
    ["zenodo", "orcid", "bootstrap"],
    ids=[
        "orcid_and_bootstrap_agree_zenodo_differs",
        "zenodo_and_bootstrap_agree_orcid_differs",
        "orcid_and_zenodo_agree_bootstrap_differs",
    ],
)
def test_disagreeing_p256_bootstrap_agrees_with_one_channel_stop(
    suite: FixtureSuite, tmp_path: Path, differing_channel: str
) -> None:
    """Codex r1: bootstrap agreeing with one channel while the other channel differs must STOP (exit 3)."""
    out_dir = tmp_path / "should_not_unpack"
    kwargs: dict[str, Any] = {
        "p256_orcid": suite.keys.p256_prod.fpr,
        "p256_zenodo": suite.keys.p256_prod.fpr,
        "p256_bootstrap": suite.keys.p256_prod.fpr,
    }
    kwargs[f"p256_{differing_channel}"] = suite.keys.p256_other.fpr
    res = _run_prod_v2(suite, out_dir=out_dir, **kwargs)
    assert_stop(res, out_dir)


@pytest.mark.parametrize(
    "differing_channel",
    ["zenodo", "orcid", "bootstrap"],
    ids=[
        "orcid_and_bootstrap_agree_zenodo_differs",
        "zenodo_and_bootstrap_agree_orcid_differs",
        "orcid_and_zenodo_agree_bootstrap_differs",
    ],
)
def test_disagreeing_slh_bootstrap_agrees_with_one_channel_stop(
    suite: FixtureSuite, tmp_path: Path, differing_channel: str
) -> None:
    """Codex r1: bootstrap agreeing with one SLH-DSA channel while the other differs must STOP (exit 3)."""
    out_dir = tmp_path / "should_not_unpack"
    kwargs: dict[str, Any] = {
        "slh_orcid": suite.keys.slh_prod.fpr,
        "slh_zenodo": suite.keys.slh_prod.fpr,
        "slh_bootstrap": suite.keys.slh_prod.fpr,
    }
    kwargs[f"slh_{differing_channel}"] = suite.keys.slh_other.fpr
    res = _run_prod_v2(suite, out_dir=out_dir, **kwargs)
    assert_stop(res, out_dir)


def test_only_one_p256_channel_error(suite: FixtureSuite, tmp_path: Path) -> None:
    out_dir = tmp_path / "should_not_unpack"
    res = _run_prod_v2(
        suite,
        p256_zenodo=None,
        p256_bootstrap=None,
        out_dir=out_dir,
    )
    assert_error(res, out_dir)


def test_only_one_slh_channel_error(suite: FixtureSuite, tmp_path: Path) -> None:
    out_dir = tmp_path / "should_not_unpack"
    res = _run_prod_v2(
        suite,
        slh_zenodo=None,
        slh_bootstrap=None,
        out_dir=out_dir,
    )
    assert_error(res, out_dir)


@pytest.mark.parametrize(
    "missing_opt",
    [
        "p256_orcid",
        "p256_zenodo",
        "p256_bootstrap",
        "slh_orcid",
        "slh_zenodo",
        "slh_bootstrap",
    ],
)
def test_missing_single_fingerprint_option_error(
    suite: FixtureSuite, tmp_path: Path, missing_opt: str
) -> None:
    out_dir = tmp_path / "should_not_unpack"
    res = _run_prod_v2(suite, out_dir=out_dir, **{missing_opt: None})
    assert_error(res, out_dir)


@pytest.mark.parametrize("dup_opt", ["--p256-orcid", "--slh-orcid"])
def test_duplicate_fingerprint_option_error(
    suite: FixtureSuite, tmp_path: Path, dup_opt: str
) -> None:
    out_dir = tmp_path / "should_not_unpack"
    val = suite.keys.p256_prod.fpr if dup_opt.startswith("--p256") else suite.keys.slh_prod.fpr
    res = _run_prod_v2(suite, out_dir=out_dir, extra_args=[dup_opt, val])
    assert_error(res, out_dir)


@pytest.mark.parametrize(
    ("opt", "bad_val"),
    [
        ("p256_zenodo", "A" * 39),
        ("p256_bootstrap", "Z" * 40),
        ("slh_zenodo", "a" * 63),
        ("slh_bootstrap", "g" * 64),
        ("slh_orcid", " ".join("a" * 64)),
    ],
    ids=[
        "p256_too_short",
        "p256_non_hex",
        "slh_too_short",
        "slh_non_hex",
        "slh_with_spaces",
    ],
)
def test_malformed_fingerprint_error(
    suite: FixtureSuite, tmp_path: Path, opt: str, bad_val: str
) -> None:
    """Malformed fingerprint is a usage error (exit 2 ERROR), not a channel disagreement (exit 3 STOP)."""
    out_dir = tmp_path / "should_not_unpack"
    res = _run_prod_v2(suite, out_dir=out_dir, **{opt: bad_val})
    assert_error(res, out_dir)


def test_removed_gpgv_sha256_option_error(suite: FixtureSuite, tmp_path: Path) -> None:
    out_dir = tmp_path / "should_not_unpack"
    res = _run_prod_v2(
        suite,
        out_dir=out_dir,
        extra_args=["--gpgv-sha256", "0" * 64],
    )
    assert_error(res, out_dir)


def test_system_gpgv_248_refused(suite: FixtureSuite, tmp_path: Path) -> None:
    assert SYSTEM_GPGV.is_file(), f"Expected system gpgv at {SYSTEM_GPGV}"
    ver = subprocess.run([str(SYSTEM_GPGV), "--version"], capture_output=True, text=True, check=True)
    assert "2.4.8" in ver.stdout.splitlines()[0], f"Unexpected system gpgv version: {ver.stdout!r}"

    out_dir = tmp_path / "should_not_unpack"
    res = _run_prod_v2(suite, gpgv=SYSTEM_GPGV, out_dir=out_dir)
    assert_error(res, out_dir)


def test_gpgv_244_failing_vectors_refused(suite: FixtureSuite, tmp_path: Path) -> None:
    """Step 2: a gpgv reporting 2.4.4 that fails the built-in release-format vectors must be rejected (exit 2)."""
    fake_gpgv = tmp_path / "fake-gpgv-244"
    fake_gpgv.write_text(
        "#!/bin/sh\n"
        "for a in \"$@\"; do\n"
        "  if [ \"$a\" = \"--version\" ]; then\n"
        "    printf 'gpgv (GnuPG) 2.4.4\\n'\n"
        "    exit 0\n"
        "  fi\n"
        "done\n"
        "exit 0\n",
        encoding="utf-8",
    )
    fake_gpgv.chmod(0o755)
    out_dir = tmp_path / "should_not_unpack"
    res = _run_prod_v2(suite, gpgv=fake_gpgv, out_dir=out_dir)
    assert_error(res, out_dir)


# ---------------------------------------------------------------------------
# 9. --out behaviour (existing directory refused; success matches release_tool.unpack; no execution)
# ---------------------------------------------------------------------------


def test_out_existing_directory_refused(suite: FixtureSuite, tmp_path: Path) -> None:
    existing = tmp_path / "existing_dir"
    existing.mkdir()
    keep = existing / "keep.txt"
    keep.write_text("untouched\n", encoding="utf-8")

    res = _run_prod_v2(suite, out_dir=existing)
    # STEWARD EDIT 2026-12-14: Gemini predicted exit 1 and flagged the text as ambiguous. The procedure now says an
    # existing --out is a usage error checked before anything else: exit 2, first stderr line "ERROR:", no ACCEPTED.
    assert res.returncode == 2, f"Expected exit 2, got {res.returncode}\nstderr: {res.stderr!r}"
    assert res.stderr.splitlines()[0].startswith("ERROR:"), res.stderr
    assert "ACCEPTED" not in res.stdout
    assert keep.read_text(encoding="utf-8") == "untouched\n"
    assert not (existing / "RELEASE.json").exists()


def test_out_dangling_symlink_refused(suite: FixtureSuite, tmp_path: Path) -> None:
    """Codex r1: a dangling symlink given as --out must fail before anything else (exit 2 ERROR, no ACCEPTED)."""
    missing_target = tmp_path / "dangling_target"
    out_link = tmp_path / "dangling_out"
    out_link.symlink_to(missing_target)
    assert out_link.is_symlink() and not out_link.exists()

    res = _run_prod_v2(suite, out_dir=out_link)
    assert_error(res)
    assert out_link.is_symlink()
    assert not missing_target.exists()


def test_out_on_success_matches_release_tool_unpack(suite: FixtureSuite, tmp_path: Path) -> None:
    out_fa = tmp_path / "unpacked_first_accept"
    res = _run_prod_v2(suite, out_dir=out_fa)
    assert_accepted(res, suite.prod_v2.sha256, expect_unpacked=True)

    out_ref = tmp_path / "unpacked_release_tool"
    parts = release_tool.parse_archive(suite.prod_v2.archive.read_bytes())
    release_tool.unpack(parts, str(out_ref))

    assert snapshot_tree(out_fa) == snapshot_tree(out_ref)


def test_out_on_success_does_not_execute_install_sh(suite: FixtureSuite, tmp_path: Path) -> None:
    sentinel = tmp_path / "install_ran.marker"
    marker_install = (
        "#!/bin/sh\n"
        "set -eu\n"
        f"printf 'EXECUTED\\n' > {shlex.quote(str(sentinel))}\n"
    ).encode("utf-8")
    synth_bytes = build_synthetic_v2_archive(
        suite.v2_parts,
        {"service/verifier/install.sh": marker_install},
    )
    synth_arch = tmp_path / "synthetic-v1-2.parts"
    synth_arch.write_bytes(synth_bytes)
    p256_sig = suite.keys.p256_prod.sign(synth_arch, tmp_path / "synth.sig")
    slh_sig = suite.keys.slh_prod.sign(synth_arch, tmp_path / "synth.slhdsa.sig")

    out_fa = tmp_path / "unpacked_synth"
    res = _run_prod_v2(suite, archive=synth_arch, sig=p256_sig, slh_sig=slh_sig, out_dir=out_fa)
    assert_accepted(res, sha256_hex(synth_bytes), expect_unpacked=True)

    out_ref = tmp_path / "unpacked_synth_ref"
    release_tool.unpack(release_tool.parse_archive(synth_bytes), str(out_ref))
    assert snapshot_tree(out_fa) == snapshot_tree(out_ref)
    assert not sentinel.exists(), "install.sh must NEVER be executed by first-accept.sh"


# ---------------------------------------------------------------------------
# 10. Substituted release tool signed by one key & Release 1 candidate (A14.3)
# ---------------------------------------------------------------------------


def _make_substituted_archive(suite: FixtureSuite, tmp_path: Path, sentinel: Path) -> Path:
    poison_install = (
        "#!/bin/sh\n"
        "set -eu\n"
        f"printf 'EXECUTED\\n' > {shlex.quote(str(sentinel))}\n"
    ).encode("utf-8")
    poison_tool = b"# SUBSTITUTED RELEASE TOOL\nraise SystemExit('poisoned')\n"
    arch_bytes = build_synthetic_v2_archive(
        suite.v2_parts,
        {
            "service/verifier/install.sh": poison_install,
            "service/verifier/release/release_tool.py": poison_tool,
        },
    )
    arch = tmp_path / "substituted-v1-2.parts"
    arch.write_bytes(arch_bytes)
    return arch


def test_substituted_release_tool_p256_only_refused_before_unpack_or_exec(
    suite: FixtureSuite, tmp_path: Path
) -> None:
    sentinel = tmp_path / "poison_executed.marker"
    arch = _make_substituted_archive(suite, tmp_path, sentinel)
    p256_sig = suite.keys.p256_prod.sign(arch, tmp_path / "sub.sig")

    out_dir = tmp_path / "should_not_exist"
    res = _run_prod_v2(
        suite,
        archive=arch,
        sig=p256_sig,
        slh_sig=suite.prod_v2.slh_sig,  # valid SLH sig for another archive, not `arch`
        out_dir=out_dir,
    )
    assert_refused_release_sig(res, out_dir)
    assert not sentinel.exists()


def test_substituted_release_tool_slh_only_refused_before_unpack_or_exec(
    suite: FixtureSuite, tmp_path: Path
) -> None:
    sentinel = tmp_path / "poison_executed.marker"
    arch = _make_substituted_archive(suite, tmp_path, sentinel)
    slh_sig = suite.keys.slh_prod.sign(arch, tmp_path / "sub.slhdsa.sig")

    out_dir = tmp_path / "should_not_exist"
    res = _run_prod_v2(
        suite,
        archive=arch,
        sig=suite.prod_v2.p256_sig,  # valid P-256 sig for another archive, not `arch`
        slh_sig=slh_sig,
        out_dir=out_dir,
    )
    assert_refused_release_sig(res, out_dir)
    assert not sentinel.exists()


def test_release_1_candidate_single_signed_refused(suite: FixtureSuite, tmp_path: Path) -> None:
    out_dir = tmp_path / "out"
    res = _run_prod_v2(
        suite,
        archive=suite.prod_v1.archive,
        sig=suite.prod_v1.p256_sig,
        slh_sig=tmp_path / "missing.slhdsa.sig",
        out_dir=out_dir,
    )
    assert_refused_release_sig(res, out_dir)


def test_release_1_candidate_dual_signed_refused(suite: FixtureSuite, tmp_path: Path) -> None:
    out_dir = tmp_path / "out"
    res = _run_prod_v2(
        suite,
        archive=suite.prod_v1.archive,
        sig=suite.prod_v1.p256_sig,
        slh_sig=suite.prod_v1.slh_sig,
        out_dir=out_dir,
    )
    assert_refused_release_sig(res, out_dir)


# ---------------------------------------------------------------------------
# 11. Archive replaced at download path while the procedure runs (one private copy)
# ---------------------------------------------------------------------------


def _write_path_swap_wrapper(
    wrapper_path: Path,
    *,
    real_bin: str,
    target_archive: Path,
    replacement_archive: Path,
    swapped_marker: Path,
    orig_size: int,
    tool_kind: str,
) -> Path:
    python_bin = shutil.which("python3") or "/usr/bin/python3"
    if tool_kind == "gpgv":
        cond = (
            "not any(a in ('--version', '-h', '--help') for a in args) "
            "and (any(os.path.isfile(a) and os.path.getsize(a) == orig_size for a in args) or '-' in args)"
        )
    elif tool_kind == "openssl":
        cond = (
            "'pkeyutl' in args "
            "and any(os.path.isfile(a) and os.path.getsize(a) == orig_size for a in args)"
        )
    else:
        raise ValueError(tool_kind)

    script = f"""#!{python_bin}
import os, shutil, sys, uuid
from pathlib import Path

args = sys.argv[1:]
orig_size = {orig_size!r}
if {cond}:
    target = Path({str(target_archive)!r})
    replacement = Path({str(replacement_archive)!r})
    tmp = target.parent / f".swap-{{os.getpid()}}-{{uuid.uuid4().hex}}"
    shutil.copy2(replacement, tmp)
    os.replace(tmp, target)
    Path({str(swapped_marker)!r}).write_text("swapped\\n", encoding="utf-8")
os.execv({real_bin!r}, [{real_bin!r}, *args])
"""
    wrapper_path.write_text(script, encoding="utf-8")
    wrapper_path.chmod(0o755)
    return wrapper_path


def _run_swap_test(suite: FixtureSuite, tmp_path: Path, tool_kind: str) -> None:
    orig_sentinel = tmp_path / "orig_install.marker"
    poison_sentinel = tmp_path / "poison_install.marker"
    swapped_marker = tmp_path / "archive_swapped.marker"

    orig_install = (
        f"#!/bin/sh\nprintf 'ORIGINAL\\n' > {shlex.quote(str(orig_sentinel))}\n"
    ).encode("utf-8")
    poison_install = (
        f"#!/bin/sh\nprintf 'POISONED\\n' > {shlex.quote(str(poison_sentinel))}\n"
    ).encode("utf-8")

    orig_bytes = build_synthetic_v2_archive(
        suite.v2_parts,
        {
            "service/verifier/install.sh": orig_install,
            "service/verifier/README.md": b"ORIGINAL_ARCHIVE_MARKER\n",
        },
    )
    poison_bytes = build_synthetic_v2_archive(
        suite.v2_parts,
        {
            "service/verifier/install.sh": poison_install,
            "service/verifier/README.md": b"POISONED_ARCHIVE_MARKER\n",
        },
    )
    assert orig_bytes != poison_bytes
    orig_sha = sha256_hex(orig_bytes)

    download_path = tmp_path / "tessera-verifier-v1-2.parts"
    download_path.write_bytes(orig_bytes)
    poison_path = tmp_path / "poison-v1-2.parts"
    poison_path.write_bytes(poison_bytes)

    p256_sig = suite.keys.p256_prod.sign(download_path, tmp_path / "orig.sig")
    slh_sig = suite.keys.slh_prod.sign(download_path, tmp_path / "orig.slhdsa.sig")

    real_bin = shutil.which(tool_kind)
    assert real_bin is not None
    bin_dir = tmp_path / "wrap_bin"
    bin_dir.mkdir()
    _write_path_swap_wrapper(
        bin_dir / tool_kind,
        real_bin=real_bin,
        target_archive=download_path,
        replacement_archive=poison_path,
        swapped_marker=swapped_marker,
        orig_size=len(orig_bytes),
        tool_kind=tool_kind,
    )

    env = dict(os.environ, PATH=f"{bin_dir}:{os.environ.get('PATH', '')}")
    out_dir = tmp_path / "unpacked"
    res = _run_prod_v2(
        suite,
        archive=download_path,
        sig=p256_sig,
        slh_sig=slh_sig,
        out_dir=out_dir,
        env=env,
    )

    assert swapped_marker.exists(), f"Expected {tool_kind} wrapper to swap download archive during run"
    assert download_path.read_bytes() == poison_bytes
    assert not orig_sentinel.exists()
    assert not poison_sentinel.exists()

    if res.returncode == 0:
        assert_accepted(res, orig_sha, expect_unpacked=True)
        assert (out_dir / "service/verifier/README.md").read_bytes() == b"ORIGINAL_ARCHIVE_MARKER\n"
    else:
        assert res.returncode == 1, f"Expected exit 0 or 1, got {res.returncode}\nstderr: {res.stderr!r}"
        err_lines = res.stderr.splitlines()
        assert err_lines and err_lines[0].startswith("REFUSED:"), (
            f"Expected REFUSED: prefix on stderr, got {res.stderr!r}"
        )
        assert not out_dir.exists()


def test_archive_replaced_during_gpgv_uses_private_copy(
    suite: FixtureSuite, tmp_path: Path
) -> None:
    _run_swap_test(suite, tmp_path, "gpgv")


def test_archive_replaced_during_openssl_uses_private_copy(
    suite: FixtureSuite, tmp_path: Path
) -> None:
    _run_swap_test(suite, tmp_path, "openssl")


# ---------------------------------------------------------------------------
# 12. Archive framing, path safety, and manifest checks (Step 7a, Codex r1)
# ---------------------------------------------------------------------------


def _sign_archive(suite: FixtureSuite, tmp_path: Path, name: str, data: bytes) -> SignedArchive:
    arch = tmp_path / name
    arch.write_bytes(data)
    p256_sig = suite.keys.p256_prod.sign(arch, tmp_path / f"{name}.sig")
    slh_sig = suite.keys.slh_prod.sign(arch, tmp_path / f"{name}.slhdsa.sig")
    return SignedArchive(archive=arch, sha256=sha256_hex(data), p256_sig=p256_sig, slh_sig=slh_sig)


def test_archive_trailing_bytes_refused(suite: FixtureSuite, tmp_path: Path) -> None:
    """Codex r1: trailing bytes ('x') after the last part must be refused both with and without --out."""
    data = suite.prod_v2.archive.read_bytes() + b"x"
    signed = _sign_archive(suite, tmp_path, "trailing.parts", data)

    res_no_out = _run_prod_v2(
        suite,
        archive=signed.archive,
        sig=signed.p256_sig,
        slh_sig=signed.slh_sig,
    )
    assert_refused_non_sig(res_no_out)

    out_dir = tmp_path / "should_not_unpack"
    res_with_out = _run_prod_v2(
        suite,
        archive=signed.archive,
        sig=signed.p256_sig,
        slh_sig=signed.slh_sig,
        out_dir=out_dir,
    )
    assert_refused_non_sig(res_with_out, out_dir)


def test_archive_part_header_nul_before_newline_refused(
    suite: FixtureSuite, tmp_path: Path
) -> None:
    """Codex r1: part header 'tessera-v1-part A 0\\x00\\n' before RELEASE.json must be refused."""
    base_bytes = build_synthetic_v2_archive(suite.v2_parts, {"A": b""})
    normal_hdr = b"tessera-v1-part A 0\n"
    assert base_bytes.startswith(normal_hdr)
    nul_bytes = b"tessera-v1-part A 0\x00\n" + base_bytes[len(normal_hdr) :]
    signed = _sign_archive(suite, tmp_path, "header-nul.parts", nul_bytes)

    out_dir = tmp_path / "should_not_unpack"
    res = _run_prod_v2(
        suite,
        archive=signed.archive,
        sig=signed.p256_sig,
        slh_sig=signed.slh_sig,
        out_dir=out_dir,
    )
    assert_refused_non_sig(res, out_dir)


@pytest.mark.parametrize("bad_path", ["A//B", "A/"], ids=["empty_component", "trailing_slash"])
def test_archive_empty_path_component_or_trailing_slash_refused(
    suite: FixtureSuite, tmp_path: Path, bad_path: str
) -> None:
    """Codex r1: empty path component (A//B) and trailing slash (A/) must be refused."""
    data = build_synthetic_v2_archive(suite.v2_parts, {bad_path: b"x\n"})
    signed = _sign_archive(suite, tmp_path, "bad-path.parts", data)

    out_dir = tmp_path / "should_not_unpack"
    res = _run_prod_v2(
        suite,
        archive=signed.archive,
        sig=signed.p256_sig,
        slh_sig=signed.slh_sig,
        out_dir=out_dir,
    )
    assert_refused_non_sig(res, out_dir)


def test_archive_file_also_directory_refused(suite: FixtureSuite, tmp_path: Path) -> None:
    """Codex r1: sorted parts 'a' and 'a/b' (file is also a directory) must be refused with and without --out."""
    data = build_synthetic_v2_archive(suite.v2_parts, {"a": b"file\n", "a/b": b"child\n"})
    signed = _sign_archive(suite, tmp_path, "file-and-dir.parts", data)

    res_no_out = _run_prod_v2(
        suite,
        archive=signed.archive,
        sig=signed.p256_sig,
        slh_sig=signed.slh_sig,
    )
    assert_refused_non_sig(res_no_out)

    out_dir = tmp_path / "should_not_unpack"
    res_with_out = _run_prod_v2(
        suite,
        archive=signed.archive,
        sig=signed.p256_sig,
        slh_sig=signed.slh_sig,
        out_dir=out_dir,
    )
    assert_refused_non_sig(res_with_out, out_dir)


@pytest.mark.parametrize(
    "case",
    [
        "codex_decoy",
        "full_keys_nested_release_1",
        "full_keys_nested_non_null_successor",
    ],
)
def test_manifest_nested_decoy_refused(
    suite: FixtureSuite, tmp_path: Path, case: str
) -> None:
    """Codex r1: nested object carrying release 2 + null successor cannot stand in for top-level fields."""
    parts = dict(suite.v2_parts)
    if case == "codex_decoy":
        manifest: dict[str, Any] = {
            "namespace": "PRODUCTION",
            "nested": {"release": "2", "release_key_successor": None},
            "release": 1,
            "release_key_successor": "A" * 40,
        }
    elif case == "full_keys_nested_release_1":
        manifest = json.loads(suite.v2_parts["RELEASE.json"].decode("utf-8"))
        manifest["release"] = "1"
        manifest["nested"] = {"release": "2", "release_key_successor": None}
    elif case == "full_keys_nested_non_null_successor":
        manifest = json.loads(suite.v2_parts["RELEASE.json"].decode("utf-8"))
        manifest["release_key_successor"] = "A" * 40
        manifest["nested"] = {"release": "2", "release_key_successor": None}
    else:
        raise ValueError(case)

    parts["RELEASE.json"] = jcs(manifest)
    data = assemble_parts(parts)
    signed = _sign_archive(suite, tmp_path, f"nested-{case}.parts", data)

    out_dir = tmp_path / "should_not_unpack"
    res = _run_prod_v2(
        suite,
        archive=signed.archive,
        sig=signed.p256_sig,
        slh_sig=signed.slh_sig,
        out_dir=out_dir,
    )
    assert_refused_non_sig(res, out_dir)


def test_manifest_release_01_refused(suite: FixtureSuite, tmp_path: Path) -> None:
    """Codex r1: non-canonical release string '01' must be refused."""
    parts = dict(suite.v2_parts)
    manifest = json.loads(suite.v2_parts["RELEASE.json"].decode("utf-8"))
    manifest["release"] = "01"
    parts["RELEASE.json"] = jcs(manifest)
    data = assemble_parts(parts)
    signed = _sign_archive(suite, tmp_path, "release-01.parts", data)

    out_dir = tmp_path / "should_not_unpack"
    res = _run_prod_v2(
        suite,
        archive=signed.archive,
        sig=signed.p256_sig,
        slh_sig=signed.slh_sig,
        out_dir=out_dir,
    )
    assert_refused_non_sig(res, out_dir)
