"""Black-box specification tests for Release 2 first-acceptance (`first-accept.sh`).

Written strictly from the published specifications without reading `first-accept.sh`:
  - docs/release-2-FIRST-ACCEPTANCE.md ("Procedure")
  - docs/phase-0-prereg-amendment-14.md ("A14": A14.2(2) last three bullets, A14.3)

A14.3 Vector-to-Test Coverage Matrix
====================================

1. "both signatures valid -> accepted"
   - test_both_signatures_valid
   - test_both_signatures_valid_armored_p256_key
   - test_both_signatures_valid_p256_fp_case_and_spaces
   - test_out_on_success_matches_release_tool_unpack
   - test_out_on_success_does_not_execute_install_sh

2. "each signature missing, extra, malformed, invalid, or by another key -> RELEASE_SIG"
   - P-256 (--sig):
     * test_p256_sig_missing
     * test_p256_sig_empty
     * test_p256_sig_extra_concatenated
     * test_p256_sig_malformed (garbage, truncated)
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

8. "a P-256 signature that gpgv accepts but rule O rejects -> RELEASE_SIG"
   - test_rule_o_rejects_armored_that_gpgv_accepts
   - test_rule_o_rejects_concatenated_that_gpgv_accepts
   - test_rule_o_rejects_new_format_header_that_gpgv_accepts
   - test_rule_o_rejects_non_minimal_length_that_gpgv_accepts

9. "the archive replaced at the download path after the checks -> unpacking uses the checked private copy, or refuses"
   - test_archive_replaced_during_gpgv_uses_private_copy
   - test_archive_replaced_during_openssl_uses_private_copy

Additional first-acceptance procedure vectors (Procedure steps 1-9 & CLI):
   - Key validation (Step 4 & Step 7):
     * test_p256_key_with_subkey
     * test_p256_key_wrong_fingerprint
     * test_p256_sig_and_key_both_other_wrong_fingerprint
     * test_slh_key_wrong_fingerprint
     * test_slh_sig_and_key_both_other_wrong_fingerprint
     * test_slh_key_other_variant_shake_256s
   - Channel count & tool pin (Steps 1-2 & CLI):
     * test_only_one_p256_channel_error
     * test_only_one_slh_channel_error
     * test_system_gpgv_248_refused
   - Output directory safety (Step 9 & CLI):
     * test_out_existing_directory_refused

Pre-Run Predictions (committed before first execution of `first-accept.sh`)
===========================================================================

- test_both_signatures_valid: PASS
- test_both_signatures_valid_armored_p256_key: PASS
- test_both_signatures_valid_p256_fp_case_and_spaces: PASS
- test_p256_sig_missing: PASS (note ambiguity: Step 3 copies files before Steps 4-7; A14.3 requires RELEASE_SIG exit 1, though a script could treat missing file at Step 3 as exit 2 ERROR)
- test_p256_sig_empty: PASS
- test_p256_sig_extra_concatenated: PASS
- test_p256_sig_malformed[garbage]: PASS
- test_p256_sig_malformed[truncated]: PASS
- test_p256_sig_invalid: PASS
- test_p256_sig_by_another_key: PASS
- test_slh_sig_missing: PASS (same Step 3 missing-file ambiguity as test_p256_sig_missing)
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
- test_out_existing_directory_refused: PASS (predicted exit 1 REFUSED per exit-code table for unpacking; note ambiguity: could instead return exit 2 ERROR if checked as a CLI usage error)
- test_out_on_success_matches_release_tool_unpack: PASS
- test_out_on_success_does_not_execute_install_sh: PASS
- test_substituted_release_tool_p256_only_refused_before_unpack_or_exec: PASS
- test_substituted_release_tool_slh_only_refused_before_unpack_or_exec: PASS
- test_release_1_candidate_single_signed_refused: PASS
- test_release_1_candidate_dual_signed_refused: FAIL (A14.1(c) & A14.3 require refusing any candidate claiming to be release 1 on the dual-signature path, and A14.3 states first acceptance is tested against the same vectors, but docs/release-2-FIRST-ACCEPTANCE.md steps 1-9 never mention inspecting RELEASE.json or checking the release number)
- test_archive_replaced_during_gpgv_uses_private_copy: PASS
- test_archive_replaced_during_openssl_uses_private_copy: PASS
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
class KeyMaterial:
    p256_prod: P256Key
    p256_other: P256Key
    p256_with_subkey: P256Key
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


def run_first_accept(
    archive: Path,
    sig: Path,
    key: Path,
    slh_sig: Path,
    slh_key: Path,
    *,
    p256_fps: list[str],
    slh_fps: list[str],
    gpgv: Path | str | None = None,
    gpgv_sha256: str | None = None,
    openssl: Path | str | None = None,
    out_dir: Path | None = None,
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
    for fp in p256_fps:
        cmd += ["--p256-fp", fp]
    for fp in slh_fps:
        cmd += ["--slh-fp", fp]
    if gpgv is not None:
        cmd += ["--gpgv", str(gpgv)]
    if gpgv_sha256 is not None:
        cmd += ["--gpgv-sha256", gpgv_sha256]
    if openssl is not None:
        cmd += ["--openssl", str(openssl)]
    if out_dir is not None:
        cmd += ["--out", str(out_dir)]
    return subprocess.run(cmd, capture_output=True, text=True, env=env)


def _run_prod_v2(
    suite: FixtureSuite,
    *,
    archive: Path | None = None,
    sig: Path | None = None,
    key: Path | None = None,
    slh_sig: Path | None = None,
    slh_key: Path | None = None,
    p256_fps: list[str] | None = None,
    slh_fps: list[str] | None = None,
    gpgv: Path | str | None = None,
    gpgv_sha256: str | None = None,
    openssl: Path | str | None = None,
    out_dir: Path | None = None,
    env: dict[str, str] | None = None,
) -> subprocess.CompletedProcess[str]:
    return run_first_accept(
        archive if archive is not None else suite.prod_v2.archive,
        sig if sig is not None else suite.prod_v2.p256_sig,
        key if key is not None else suite.keys.p256_prod.pub_path,
        slh_sig if slh_sig is not None else suite.prod_v2.slh_sig,
        slh_key if slh_key is not None else suite.keys.slh_prod.pub_der_path,
        p256_fps=p256_fps if p256_fps is not None else [suite.keys.p256_prod.fpr, suite.keys.p256_prod.fpr],
        slh_fps=slh_fps if slh_fps is not None else [suite.keys.slh_prod.fpr, suite.keys.slh_prod.fpr],
        gpgv=gpgv,
        gpgv_sha256=gpgv_sha256,
        openssl=openssl,
        out_dir=out_dir,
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

    slh_prod = make_slh("prod", SLH_ALG)
    slh_other = make_slh("other", SLH_ALG)
    slh_shake = make_slh("shake", SLH_SHAKE_ALG)

    yield KeyMaterial(
        p256_prod=p256_prod,
        p256_other=p256_other,
        p256_with_subkey=p256_with_subkey,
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
    spaced_lower = " ".join(fpr.lower()[i : i + 4] for i in range(0, len(fpr), 4))
    res = _run_prod_v2(suite, p256_fps=[fpr.upper(), spaced_lower])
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
        p256_fps=[subkey.fpr, subkey.fpr],
        out_dir=out_dir,
    )
    assert_refused_release_sig(res, out_dir)


def test_p256_key_wrong_fingerprint(suite: FixtureSuite, tmp_path: Path) -> None:
    out_dir = tmp_path / "out"
    res = _run_prod_v2(
        suite,
        key=suite.keys.p256_other.pub_path,
        p256_fps=[suite.keys.p256_prod.fpr, suite.keys.p256_prod.fpr],
        out_dir=out_dir,
    )
    assert_refused_release_sig(res, out_dir)


def test_p256_sig_and_key_both_other_wrong_fingerprint(suite: FixtureSuite, tmp_path: Path) -> None:
    out_dir = tmp_path / "out"
    res = _run_prod_v2(
        suite,
        sig=suite.prod_v2_p256_other_sig,
        key=suite.keys.p256_other.pub_path,
        p256_fps=[suite.keys.p256_prod.fpr, suite.keys.p256_prod.fpr],
        out_dir=out_dir,
    )
    assert_refused_release_sig(res, out_dir)


def test_slh_key_wrong_fingerprint(suite: FixtureSuite, tmp_path: Path) -> None:
    out_dir = tmp_path / "out"
    res = _run_prod_v2(
        suite,
        slh_key=suite.keys.slh_prod.pub_der_path,
        slh_fps=[suite.keys.slh_other.fpr, suite.keys.slh_other.fpr],
        out_dir=out_dir,
    )
    assert_refused_release_sig(res, out_dir)


def test_slh_sig_and_key_both_other_wrong_fingerprint(suite: FixtureSuite, tmp_path: Path) -> None:
    out_dir = tmp_path / "out"
    res = _run_prod_v2(
        suite,
        slh_sig=suite.prod_v2_slh_other_sig,
        slh_key=suite.keys.slh_other.pub_der_path,
        slh_fps=[suite.keys.slh_prod.fpr, suite.keys.slh_prod.fpr],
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
        slh_fps=[shake.fpr, shake.fpr],
        out_dir=out_dir,
    )
    assert_refused_release_sig(res, out_dir)


# ---------------------------------------------------------------------------
# 8. Channel disagreement (STOP, exit 3) & single channel / bad gpgv (ERROR, exit 2)
# ---------------------------------------------------------------------------


def test_disagreeing_p256_fingerprints_stop(suite: FixtureSuite, tmp_path: Path) -> None:
    out_dir = tmp_path / "should_not_unpack"
    res = _run_prod_v2(
        suite,
        p256_fps=[suite.keys.p256_prod.fpr, suite.keys.p256_other.fpr],
        out_dir=out_dir,
    )
    assert_stop(res, out_dir)


def test_disagreeing_slh_fingerprints_stop(suite: FixtureSuite, tmp_path: Path) -> None:
    out_dir = tmp_path / "should_not_unpack"
    res = _run_prod_v2(
        suite,
        slh_fps=[suite.keys.slh_prod.fpr, suite.keys.slh_other.fpr],
        out_dir=out_dir,
    )
    assert_stop(res, out_dir)


def test_only_one_p256_channel_error(suite: FixtureSuite, tmp_path: Path) -> None:
    out_dir = tmp_path / "should_not_unpack"
    res = _run_prod_v2(
        suite,
        p256_fps=[suite.keys.p256_prod.fpr],
        out_dir=out_dir,
    )
    assert_error(res, out_dir)


def test_only_one_slh_channel_error(suite: FixtureSuite, tmp_path: Path) -> None:
    out_dir = tmp_path / "should_not_unpack"
    res = _run_prod_v2(
        suite,
        slh_fps=[suite.keys.slh_prod.fpr],
        out_dir=out_dir,
    )
    assert_error(res, out_dir)


def test_system_gpgv_248_refused(suite: FixtureSuite, tmp_path: Path) -> None:
    assert SYSTEM_GPGV.is_file(), f"Expected system gpgv at {SYSTEM_GPGV}"
    ver = subprocess.run([str(SYSTEM_GPGV), "--version"], capture_output=True, text=True, check=True)
    assert "2.4.8" in ver.stdout.splitlines()[0], f"Unexpected system gpgv version: {ver.stdout!r}"

    out_dir = tmp_path / "should_not_unpack"
    res = _run_prod_v2(suite, gpgv=SYSTEM_GPGV, out_dir=out_dir)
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
