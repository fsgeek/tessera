"""Black-box specification tests for Release 2 dual-signature `release_tool.py acquire`.

Written independently from the specification documents (not from the implementation of `acquire`):
  - docs/release-2-acquire-interface.md ("Interface")
  - docs/phase-0-prereg-amendment-14.md ("A14": A14.1(c), A14.2 R3a & R5a, A14.3)
  - docs/release-2-BUILD-BRIEF.md ("Brief": items 1-2)

Specification-to-test traceability matrix
=========================================

1. Valid dual-signature acceptance
   - test_both_signatures_valid_without_out
     * Interface (Behaviour): "On success: exit 0 and a line beginning `ACQUIRED`. ... without
       `--out`, nothing is written."
     * A14.3: "both signatures valid -> accepted"
   - test_both_signatures_valid_with_out_unpacks_and_runs_install
     * Interface (Behaviour): "On success: exit 0 and a line beginning `ACQUIRED`. With `--out`,
       the archive is unpacked into the new directory DIR and its `install.sh` runs"
   - test_both_signatures_valid_test_namespace
     * Interface (Invocation): "[--namespace PRODUCTION|TEST]"
     * A14.1(c): "The rest of R3 is preserved unchanged: ... and the TEST rules."
   - test_namespace_mismatch_refused_without_release_sig_prefix
     * Interface (Behaviour): "Other refusals (R2 equalities, namespace mismatch) keep release 1's
       wording without the `RELEASE_SIG` prefix."

2. OpenPGP P-256 signature (`SIG`) failures (with valid `SLHSIG`)
   - test_p256_sig_missing
     * Interface (Behaviour #1): "`SIG` missing, empty, malformed, holding more than one
       signature, invalid, or made by a key other than `F`" -> `REFUSED: RELEASE_SIG: <reason>`.
     * A14.1(c): "A missing, extra, malformed or invalid signature of either kind refuses the
       release with the acquisition error `RELEASE_SIG`."
     * A14.3: "each signature missing, extra, malformed, invalid, or by another key ->
       `RELEASE_SIG`"
   - test_p256_sig_empty
     * Interface (Behaviour #1): "`SIG` ... empty ..." -> `REFUSED: RELEASE_SIG:`.
   - test_p256_sig_malformed
     * Interface (Behaviour #1): "`SIG` ... malformed ..." -> `REFUSED: RELEASE_SIG:`.
     * A14.3: "each signature ... malformed ... -> `RELEASE_SIG`".
   - test_p256_sig_holding_two_signatures
     * Interface (Behaviour #1): "`SIG` ... holding more than one signature ..." ->
       `REFUSED: RELEASE_SIG:`.
     * A14.1(c): "validates exactly one unarmored signature against rule O's grammar" /
       "A missing, extra, malformed or invalid signature of either kind refuses the release
       with the acquisition error `RELEASE_SIG`."
   - test_p256_sig_invalid_corrupted
     * Interface (Behaviour #1): "`SIG` ... invalid ..." -> `REFUSED: RELEASE_SIG:`.
     * A14.3: "each signature ... invalid ... -> `RELEASE_SIG`".
   - test_p256_sig_by_another_key
     * Interface (Behaviour #1): "`SIG` ... made by a key other than `F`" ->
       `REFUSED: RELEASE_SIG:`.
     * A14.3: "each signature ... by another key -> `RELEASE_SIG`".
   - test_p256_sig_by_another_key_when_other_key_offered
     * Interface (Behaviour #1): "`SIG` ... made by a key other than `F`" ->
       `REFUSED: RELEASE_SIG:`.
     * A14.1(c): "confirms the authenticated primary-key identity (the currently authenticated
       production key under R5: the bootstrapped key; from release 2 no successor is
       authenticated, A14.1(d))".
   - test_p256_key_file_mismatch_with_fingerprint
     * Interface (Invocation & Behaviour #1): "`F`, `KEY`: the P-256 release key's full v4
       fingerprint (obtained out of band, R5) and a file holding that public key."
     * A14.3: "disagreeing bootstrap fingerprints -> stop".

3. SLH-DSA-SHA2-256s signature (`SLHSIG`) failures (with valid `SIG`)
   - test_slh_sig_missing
     * Interface (Behaviour #2): "`SLHSIG` missing, not exactly 29,792 bytes (29,791, 29,793,
       truncated, empty), invalid, or made by another key" -> `REFUSED: RELEASE_SIG:`.
     * A14.3: "each signature missing, extra, malformed, invalid, or by another key ->
       `RELEASE_SIG`".
   - test_slh_sig_empty
     * Interface (Behaviour #2): "`SLHSIG` ... empty ..." -> `REFUSED: RELEASE_SIG:`.
   - test_slh_sig_malformed
     * Interface (Behaviour #2): "`SLHSIG` ... not exactly 29,792 bytes ... invalid" ->
       `REFUSED: RELEASE_SIG:`.
     * A14.1(c): "A missing, extra, malformed or invalid signature of either kind refuses the
       release with the acquisition error `RELEASE_SIG`."
   - test_slh_sig_holding_two_signatures
     * Interface (Invocation & Behaviour #2): "`SLHSIG`: ... exactly 29,792 bytes ... Nothing
       before or after." / A14.1(c) & A14.3: "each signature ... extra ... -> `RELEASE_SIG`".
   - test_slh_sig_invalid_corrupted
     * Interface (Behaviour #2): "`SLHSIG` ... invalid ..." -> `REFUSED: RELEASE_SIG:`.
     * A14.3: "each signature ... invalid ... -> `RELEASE_SIG`".
   - test_slh_sig_by_another_key
     * Interface (Behaviour #2): "`SLHSIG` ... made by another key" -> `REFUSED: RELEASE_SIG:`.
     * A14.3: "each signature ... by another key -> `RELEASE_SIG`".
   - test_slh_sig_by_another_key_when_other_key_offered
     * Interface (Behaviour #2 & #3): "`SLHSIG` ... made by another key" and
       "`SHA-256(SLHPUB bytes) != SF`" -> `REFUSED: RELEASE_SIG:`.
     * A14.2 R5a: "A relying party checks the fingerprint of the bytes it actually uses."

4. SLH-DSA exact length and truncation checks
   - test_slh_sig_29791_bytes
     * Interface (Behaviour #2): "`SLHSIG` ... not exactly 29,792 bytes (29,791, 29,793,
       truncated, empty)" -> `REFUSED: RELEASE_SIG:`.
     * A14.2 R3a: "containing exactly the raw signature: 29,792 bytes, nothing before or after."
   - test_slh_sig_29793_bytes
     * Interface (Behaviour #2): "`SLHSIG` ... not exactly 29,792 bytes (29,791, 29,793, ...)"
       -> `REFUSED: RELEASE_SIG:`.
     * A14.3: "a 29,793-byte or truncated SLH-DSA file -> `RELEASE_SIG`".
   - test_slh_sig_truncated
     * Interface (Behaviour #2): "`SLHSIG` ... truncated ..." -> `REFUSED: RELEASE_SIG:`.
     * A14.3: "a 29,793-byte or truncated SLH-DSA file -> `RELEASE_SIG`".

5. SLH-DSA fingerprint and public-key checks
   - test_slh_fingerprint_mismatch_with_key_bytes
     * Interface (Behaviour #3): "`SHA-256(SLHPUB bytes) != SF`" -> `REFUSED: RELEASE_SIG:`.
     * A14.2 R5a: "The key's identity is its fingerprint: the lowercase hex SHA-256 of its
       public key's DER SubjectPublicKeyInfo encoding. ... A relying party checks the
       fingerprint of the bytes it actually uses."
     * A14.3: "disagreeing bootstrap fingerprints -> stop".
   - test_slh_fingerprint_malformed
     * Interface (Behaviour #3): "or `SF` not 64 lowercase hex characters" ->
       `REFUSED: RELEASE_SIG:`.
     * Brief #1: "verified under the out-of-band fingerprint (SHA-256 of the DER SPKI,
       lowercase hex)."
   - test_slh_key_missing_or_pem_instead_of_der
     * Interface (Invocation & Behaviour #2-#3): "`SLHPUB`: the SLH-DSA public key as DER
       SubjectPublicKeyInfo (`release-slhdsa-<fingerprint>.pub.der`)."

6. Cross-archive mismatch (two signatures over different archives)
   - test_signatures_over_different_archives_p256_matches_slh_other
     * Interface (Behaviour #4): "the two signatures valid but over different archives (each
       over some archive, not both over `ARCHIVE`)" -> `REFUSED: RELEASE_SIG:`.
     * A14.3: "the two signatures over different archives -> `RELEASE_SIG`".
   - test_signatures_over_different_archives_slh_matches_p256_other
     * Interface (Behaviour #4) & A14.3: "the two signatures over different archives ->
       `RELEASE_SIG`".
   - test_both_signatures_valid_over_other_archive_not_presented
     * Interface (Behaviour #4): "(each over some archive, not both over `ARCHIVE`)" ->
       `REFUSED: RELEASE_SIG:`.
   - test_archive_mutated_by_one_byte_after_signing
     * A14.1(c) & A14.2 R3a: both signatures must verify "over the same exact archive bytes".

7. Release 1 candidate refused on this path
   - test_release_1_candidate_refused_even_when_dual_signed
     * Interface (Behaviour #5): "a candidate whose manifest says release `1`: refused on this
       path whatever its signatures (release 1 is checked only by retained bytes or an
       independently authenticated digest)" -> `REFUSED: RELEASE_SIG:`.
     * A14.1(c): "A release whose number is 1 is not accepted by this procedure, whatever it
       claims".
     * A14.3: "a candidate claiming to be release 1 -> refused on this path".
   - test_release_1_candidate_refused_when_single_signed
     * Interface (Behaviour #5 & #6) & A14.1(c): release 1 with only P-256 signature is
       refused with `REFUSED: RELEASE_SIG:` and `--out DIR` is not created.

8. Substituted file inside an archive signed by only one key (pre-execution refusal)
   - test_substituted_archive_signed_by_p256_only_refused_before_unpack_or_exec
     * Interface (Behaviour): "On any refusal: exit 1, a line on stderr beginning `REFUSED:`,
       DIR is not created and nothing from the archive is executed or unpacked." / "Both
       signatures are checked, in either order, before any unpacking or execution."
     * A14.3: "a substituted release tool inside a correctly signed-by-one-key archive ->
       refused before execution".
   - test_substituted_archive_signed_by_slh_only_refused_before_unpack_or_exec
     * Interface (Behaviour) & A14.3: symmetric case where substituted archive is signed only
       by the SLH-DSA key; refused with `REFUSED: RELEASE_SIG:`, nothing unpacked or executed.

9. No fallback when only one signature verifies
   - test_no_fallback_when_slh_flags_omitted
     * Interface (Invocation & Behaviour #6): "--slh-sig SLHSIG --slh-key SLHPUB
       --slh-fingerprint SF" are required; "any case where only one of the two signatures
       verifies: there is no fallback to one signature."
     * A14.1(c): "there is no fallback to one signature."
   - test_no_fallback_when_only_p256_verifies
     * Interface (Behaviour #6): "any case where only one of the two signatures verifies:
       there is no fallback to one signature." -> `REFUSED: RELEASE_SIG:`.
   - test_no_fallback_when_only_slh_verifies
     * Interface (Behaviour #6): "any case where only one of the two signatures verifies:
       there is no fallback to one signature." -> `REFUSED: RELEASE_SIG:`.

10. P-256 signature accepted by `gpgv` but rejected by rule O
    - test_p256_sig_accepted_by_gpgv_but_rejected_by_rule_o_armored
      * A14.2 R5a: "exactly one unarmored v4 signature packet by the authenticated primary key
        (rule O ...), ... refusal whenever rule O rejects even if `gpgv` accepts".
      * A14.3: "a P-256 signature that `gpgv` accepts but rule O rejects -> `RELEASE_SIG`".
      * Interface (Invocation & Behaviour #1): "`SIG`: its unarmored OpenPGP signature".
    - test_p256_sig_accepted_by_gpgv_but_rejected_by_rule_o_doubled
      * A14.2 R5a & A14.3: two concatenated valid P-256 signatures over `ARCHIVE` — verified
        accepted by `gpgv` (exit 0) yet rejected by rule O -> `REFUSED: RELEASE_SIG:`.

11. Archive replaced on disk after reading (one private copy)
    - test_archive_replaced_on_disk_after_reading_uses_private_copy
      * Interface (Behaviour, "One private copy"): "`ARCHIVE` and both signatures are read
        once; both checks and any unpacking use that copy and nothing is re-read from the given
        paths. Replacing `ARCHIVE` on disk after the tool has read it must not change what is
        checked or unpacked."
      * A14.3: "the archive replaced at the download path after the checks -> unpacking uses
        the checked private copy, or refuses."
      * Tested black-box via the documented `--gpgv` and `--openssl` CLI hooks, which
        atomically swap `ARCHIVE` on disk with a poisoned R2-valid archive once the first
        signature verification completes.
"""

from __future__ import annotations

import base64
import hashlib
import json
import os
import shlex
import shutil
import subprocess
from dataclasses import dataclass
from pathlib import Path

import pytest

HERE = Path(__file__).resolve().parents[1]
REPO = HERE.parent.parent
RELEASE_TOOL = HERE / "release" / "release_tool.py"

SLH_SIG_LEN = 29_792
SLH_ALG = "SLH-DSA-SHA2-256s"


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
    return res.returncode == 0 and SLH_ALG in res.stdout


pytestmark = [
    pytest.mark.skipif(not _has_gpg_and_gpgv(), reason="gpg and gpgv are required"),
    pytest.mark.skipif(
        not _has_openssl_slhdsa(),
        reason=f"OpenSSL >= 3.5 with {SLH_ALG} support is required",
    ),
]


# ---------------------------------------------------------------------------
# Pure archive manipulation helpers (black-box; no import of release_tool.py)
# ---------------------------------------------------------------------------


def sha256_hex(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def jcs(obj: object) -> bytes:
    """Deterministic JSON serialization matching Tessera's JCS subset."""
    return json.dumps(obj, sort_keys=True, separators=(",", ":"), ensure_ascii=False).encode("utf-8")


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


def derive_archive(
    base_v1_parts: dict[str, bytes],
    *,
    namespace: str = "PRODUCTION",
    release: str = "2",
    overrides: dict[str, bytes] | None = None,
) -> bytes:
    """Derive a conforming R1/R2 archive from a release-1 base archive."""
    prefix = f"service/verifier/release/v1-{release}/"
    if namespace == "TEST":
        prefix = f"service/verifier/release/v1-TEST-{release}/"

    new_parts: dict[str, bytes] = {}
    for path, body in base_v1_parts.items():
        if path == "RELEASE.json":
            continue
        new_path = path.replace("service/verifier/release/v1-1/", prefix)
        if namespace == "TEST" and new_path.endswith("release_constants.py"):
            body = body.replace(b"NAMESPACE = 'PRODUCTION'", b"NAMESPACE = 'TEST'")
        new_parts[new_path] = body

    if overrides:
        for path, body in overrides.items():
            new_parts[path] = body

    manifest = json.loads(base_v1_parts["RELEASE.json"].decode("utf-8"))
    manifest["namespace"] = namespace
    manifest["release"] = release
    manifest["release_key_successor"] = None
    manifest["parts"] = {p: sha256_hex(b) for p, b in new_parts.items()}
    new_parts["RELEASE.json"] = jcs(manifest)
    return assemble_parts(new_parts)


def assert_archive_passes_inspect(archive_path: Path) -> None:
    """Sanity-check that a test fixture archive passes R1/R2 inspection."""
    res = subprocess.run(
        ["python3", str(RELEASE_TOOL), "inspect", str(archive_path)],
        capture_output=True,
        text=True,
    )
    assert res.returncode == 0, f"Fixture archive failed inspect: {res.stdout}\n{res.stderr}"


# ---------------------------------------------------------------------------
# OpenPGP & OpenSSL signing helpers
# ---------------------------------------------------------------------------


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
    """Wrap a binary OpenPGP signature packet in valid RFC 4880 ASCII armor."""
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


def flip_bit(data: bytes, index: int) -> bytes:
    buf = bytearray(data)
    buf[index] ^= 0x01
    return bytes(buf)


def run_gpgv(sig_path: Path, archive_path: Path, keyring_path: Path, homedir: Path) -> subprocess.CompletedProcess[str]:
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


@dataclass(frozen=True)
class P256Key:
    fpr: str
    pub_path: Path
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
    fpr: str
    priv_pem_path: Path
    pub_der_path: Path
    pub_pem_path: Path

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
    p256_sig: Path
    slh_sig: Path


@dataclass(frozen=True)
class KeyMaterial:
    p256_prod: P256Key
    p256_other: P256Key
    slh_prod: SlhDsaKey
    slh_other: SlhDsaKey


@dataclass(frozen=True)
class FixtureSuite:
    keys: KeyMaterial
    base_v1_parts: dict[str, bytes]
    prod_v2: SignedArchive
    prod_v2_p256_other_sig: Path
    prod_v2_slh_other_sig: Path
    prod_v2_alt: SignedArchive
    prod_v1: SignedArchive
    test_v2: SignedArchive


# ---------------------------------------------------------------------------
# Subprocess invocation & assertion helpers
# ---------------------------------------------------------------------------


def run_acquire(
    archive: Path,
    sig: Path,
    *,
    fingerprint: str,
    key: Path,
    slh_sig: Path,
    slh_key: Path,
    slh_fingerprint: str,
    namespace: str | None = None,
    out_dir: Path | None = None,
    gpgv: Path | str | None = None,
    openssl: Path | str | None = None,
) -> subprocess.CompletedProcess[str]:
    cmd = [
        "python3",
        str(RELEASE_TOOL),
        "acquire",
        str(archive),
        str(sig),
        "--fingerprint",
        fingerprint,
        "--key",
        str(key),
        "--slh-sig",
        str(slh_sig),
        "--slh-key",
        str(slh_key),
        "--slh-fingerprint",
        slh_fingerprint,
    ]
    if namespace is not None:
        cmd += ["--namespace", namespace]
    if out_dir is not None:
        cmd += ["--out", str(out_dir)]
    if gpgv is not None:
        cmd += ["--gpgv", str(gpgv)]
    if openssl is not None:
        cmd += ["--openssl", str(openssl)]
    return subprocess.run(cmd, capture_output=True, text=True)


def _has_prefix_line(text: str, prefix: str) -> bool:
    return any(line.startswith(prefix) for line in text.splitlines())


def assert_acquired(res: subprocess.CompletedProcess[str]) -> None:
    assert res.returncode == 0, f"Expected exit 0, got {res.returncode}\nstdout: {res.stdout}\nstderr: {res.stderr}"
    assert _has_prefix_line(res.stdout, "ACQUIRED"), (
        f"Expected stdout line starting with 'ACQUIRED'\nstdout: {res.stdout}\nstderr: {res.stderr}"
    )


def assert_refused_release_sig(
    res: subprocess.CompletedProcess[str],
    out_dir: Path | None = None,
) -> None:
    assert res.returncode == 1, f"Expected exit 1, got {res.returncode}\nstdout: {res.stdout}\nstderr: {res.stderr}"
    assert _has_prefix_line(res.stderr, "REFUSED: RELEASE_SIG:"), (
        f"Expected stderr line starting with 'REFUSED: RELEASE_SIG:'\nstdout: {res.stdout}\nstderr: {res.stderr}"
    )
    assert not _has_prefix_line(res.stdout, "ACQUIRED"), (
        f"Unexpected ACQUIRED line on refusal\nstdout: {res.stdout}\nstderr: {res.stderr}"
    )
    if out_dir is not None:
        assert not out_dir.exists(), f"--out directory {out_dir} must not be created on refusal"


def assert_refused_non_sig(
    res: subprocess.CompletedProcess[str],
    out_dir: Path | None = None,
) -> None:
    assert res.returncode == 1, f"Expected exit 1, got {res.returncode}\nstdout: {res.stdout}\nstderr: {res.stderr}"
    assert _has_prefix_line(res.stderr, "REFUSED:"), (
        f"Expected stderr line starting with 'REFUSED:'\nstdout: {res.stdout}\nstderr: {res.stderr}"
    )
    assert not _has_prefix_line(res.stderr, "REFUSED: RELEASE_SIG:"), (
        f"Expected refusal WITHOUT 'RELEASE_SIG:' prefix\nstdout: {res.stdout}\nstderr: {res.stderr}"
    )
    assert not _has_prefix_line(res.stdout, "ACQUIRED"), (
        f"Unexpected ACQUIRED line on refusal\nstdout: {res.stdout}\nstderr: {res.stderr}"
    )
    if out_dir is not None:
        assert not out_dir.exists(), f"--out directory {out_dir} must not be created on refusal"


# ---------------------------------------------------------------------------
# Session-scoped fixtures (keys & baseline signatures cached per session)
# ---------------------------------------------------------------------------


@pytest.fixture(scope="session")
def keys(tmp_path_factory: pytest.TempPathFactory) -> KeyMaterial:
    root = tmp_path_factory.mktemp("release2_keys")

    # 1. Generate two throwaway primary-only P-256 OpenPGP keys in an isolated GNUPGHOME.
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

    def make_p256(label: str, uid: str) -> P256Key:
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
        assert len(fprs) == 1, f"Expected primary-only key, got fingerprints: {fprs}"
        fpr = fprs[0]
        pub_bytes = subprocess.run(
            gpg_base + ["--export", fpr],
            check=True,
            capture_output=True,
            env=env,
        ).stdout
        assert pub_bytes
        pub_path = root / f"p256-{label}-{fpr}.pub.pgp"
        pub_path.write_bytes(pub_bytes)
        return P256Key(fpr=fpr, pub_path=pub_path, homedir=gnupghome)

    p256_prod = make_p256("prod", "THROWAWAY Release-2 P-256 prod <r2-prod@invalid>")
    p256_other = make_p256("other", "THROWAWAY Release-2 P-256 other <r2-other@invalid>")

    # 2. Generate two throwaway SLH-DSA-SHA2-256s keys with OpenSSL >= 3.5.
    def make_slh(label: str) -> SlhDsaKey:
        priv_pem = root / f"slh-{label}.priv.pem"
        tmp_der = root / f"slh-{label}.pub.der"
        pub_pem = root / f"slh-{label}.pub.pem"
        subprocess.run(
            ["openssl", "genpkey", "-algorithm", SLH_ALG, "-out", str(priv_pem)],
            check=True,
            capture_output=True,
        )
        subprocess.run(
            ["openssl", "pkey", "-in", str(priv_pem), "-pubout", "-outform", "DER", "-out", str(tmp_der)],
            check=True,
            capture_output=True,
        )
        subprocess.run(
            ["openssl", "pkey", "-in", str(priv_pem), "-pubout", "-outform", "PEM", "-out", str(pub_pem)],
            check=True,
            capture_output=True,
        )
        der_bytes = tmp_der.read_bytes()
        assert der_bytes
        fpr = sha256_hex(der_bytes)
        assert len(fpr) == 64 and fpr == fpr.lower()
        pub_der = root / f"release-slhdsa-{fpr}.pub.der"
        tmp_der.rename(pub_der)
        return SlhDsaKey(fpr=fpr, priv_pem_path=priv_pem, pub_der_path=pub_der, pub_pem_path=pub_pem)

    slh_prod = make_slh("prod")
    slh_other = make_slh("other")

    yield KeyMaterial(
        p256_prod=p256_prod,
        p256_other=p256_other,
        slh_prod=slh_prod,
        slh_other=slh_other,
    )

    subprocess.run(["gpgconf", "--homedir", str(gnupghome), "--kill", "all"], check=False, capture_output=True)


@pytest.fixture(scope="session")
def suite(tmp_path_factory: pytest.TempPathFactory, keys: KeyMaterial) -> FixtureSuite:
    root = tmp_path_factory.mktemp("release2_archives")

    # Build a genuine release-1 archive from HEAD using the CLI (black-box).
    build_dir = root / "build_v1"
    build_dir.mkdir()
    res = subprocess.run(
        [
            "python3",
            str(RELEASE_TOOL),
            "build",
            "--repo",
            str(REPO),
            "--commit",
            "HEAD",
            "--namespace",
            "PRODUCTION",
            "--release",
            "1",
            "--out",
            str(build_dir),
        ],
        check=True,
        capture_output=True,
        text=True,
    )
    assert res.returncode == 0
    v1_path = build_dir / "tessera-verifier-v1-1.parts"
    base_v1_parts = parse_parts(v1_path.read_bytes())

    def make_signed(name: str, archive_bytes: bytes) -> SignedArchive:
        arch = root / name
        arch.write_bytes(archive_bytes)
        assert_archive_passes_inspect(arch)
        p256_sig = keys.p256_prod.sign(arch, root / f"{name}.sig")
        slh_sig = keys.slh_prod.sign(arch, root / f"{name}.slhdsa.sig")
        return SignedArchive(archive=arch, p256_sig=p256_sig, slh_sig=slh_sig)

    prod_v2_bytes = derive_archive(base_v1_parts, namespace="PRODUCTION", release="2")
    prod_v2 = make_signed("tessera-verifier-v1-2.parts", prod_v2_bytes)

    prod_v2_p256_other_sig = keys.p256_other.sign(
        prod_v2.archive, root / "tessera-verifier-v1-2.parts.other.sig"
    )
    prod_v2_slh_other_sig = keys.slh_other.sign(
        prod_v2.archive, root / "tessera-verifier-v1-2.parts.other.slhdsa.sig"
    )

    alt_readme = base_v1_parts["service/verifier/README.md"] + b"\n# alternate release-2 candidate\n"
    prod_v2_alt_bytes = derive_archive(
        base_v1_parts,
        namespace="PRODUCTION",
        release="2",
        overrides={"service/verifier/README.md": alt_readme},
    )
    assert prod_v2_alt_bytes != prod_v2_bytes
    prod_v2_alt = make_signed("tessera-verifier-v1-2-alt.parts", prod_v2_alt_bytes)

    prod_v1 = make_signed("tessera-verifier-v1-1.parts", v1_path.read_bytes())

    test_v2_bytes = derive_archive(base_v1_parts, namespace="TEST", release="2")
    test_v2 = make_signed("tessera-verifier-v1-TEST-2.parts", test_v2_bytes)

    return FixtureSuite(
        keys=keys,
        base_v1_parts=base_v1_parts,
        prod_v2=prod_v2,
        prod_v2_p256_other_sig=prod_v2_p256_other_sig,
        prod_v2_slh_other_sig=prod_v2_slh_other_sig,
        prod_v2_alt=prod_v2_alt,
        prod_v1=prod_v1,
        test_v2=test_v2,
    )


def _acquire_prod_v2(
    suite: FixtureSuite,
    *,
    archive: Path | None = None,
    sig: Path | None = None,
    fingerprint: str | None = None,
    key: Path | None = None,
    slh_sig: Path | None = None,
    slh_key: Path | None = None,
    slh_fingerprint: str | None = None,
    namespace: str | None = None,
    out_dir: Path | None = None,
    gpgv: Path | str | None = None,
    openssl: Path | str | None = None,
) -> subprocess.CompletedProcess[str]:
    return run_acquire(
        archive if archive is not None else suite.prod_v2.archive,
        sig if sig is not None else suite.prod_v2.p256_sig,
        fingerprint=fingerprint if fingerprint is not None else suite.keys.p256_prod.fpr,
        key=key if key is not None else suite.keys.p256_prod.pub_path,
        slh_sig=slh_sig if slh_sig is not None else suite.prod_v2.slh_sig,
        slh_key=slh_key if slh_key is not None else suite.keys.slh_prod.pub_der_path,
        slh_fingerprint=slh_fingerprint if slh_fingerprint is not None else suite.keys.slh_prod.fpr,
        namespace=namespace,
        out_dir=out_dir,
        gpgv=gpgv,
        openssl=openssl,
    )


# ---------------------------------------------------------------------------
# 1. Valid dual-signature acceptance & non-signature refusal
# ---------------------------------------------------------------------------


def test_both_signatures_valid_without_out(suite: FixtureSuite) -> None:
    res = _acquire_prod_v2(suite)
    assert_acquired(res)


def test_both_signatures_valid_with_out_unpacks_and_runs_install(
    suite: FixtureSuite, tmp_path: Path
) -> None:
    install_marker = tmp_path / "install_ran.marker"
    install_script = (
        "#!/bin/sh\n"
        "set -eu\n"
        f"printf 'installed\\n' > {shlex.quote(str(install_marker))}\n"
    ).encode("utf-8")
    arch_bytes = derive_archive(
        suite.base_v1_parts,
        namespace="PRODUCTION",
        release="2",
        overrides={"service/verifier/install.sh": install_script},
    )
    arch = tmp_path / "tessera-verifier-v1-2.parts"
    arch.write_bytes(arch_bytes)
    assert_archive_passes_inspect(arch)
    p256_sig = suite.keys.p256_prod.sign(arch, tmp_path / "v2.sig")
    slh_sig = suite.keys.slh_prod.sign(arch, tmp_path / "v2.slhdsa.sig")

    out_dir = tmp_path / "unpacked"
    res = _acquire_prod_v2(suite, archive=arch, sig=p256_sig, slh_sig=slh_sig, out_dir=out_dir)
    assert_acquired(res)
    assert out_dir.is_dir()
    assert (out_dir / "RELEASE.json").is_file()
    assert install_marker.is_file() and install_marker.read_text() == "installed\n"


def test_both_signatures_valid_test_namespace(suite: FixtureSuite) -> None:
    res = _acquire_prod_v2(
        suite,
        archive=suite.test_v2.archive,
        sig=suite.test_v2.p256_sig,
        slh_sig=suite.test_v2.slh_sig,
        namespace="TEST",
    )
    assert_acquired(res)


def test_namespace_mismatch_refused_without_release_sig_prefix(
    suite: FixtureSuite, tmp_path: Path
) -> None:
    out_dir = tmp_path / "should_not_exist"
    # Validly dual-signed TEST release 2 acquired with default (PRODUCTION) namespace.
    res = _acquire_prod_v2(
        suite,
        archive=suite.test_v2.archive,
        sig=suite.test_v2.p256_sig,
        slh_sig=suite.test_v2.slh_sig,
        out_dir=out_dir,
    )
    assert_refused_non_sig(res, out_dir)


# ---------------------------------------------------------------------------
# 2. OpenPGP P-256 signature (`SIG`) failures
# ---------------------------------------------------------------------------


def test_p256_sig_missing(suite: FixtureSuite, tmp_path: Path) -> None:
    out_dir = tmp_path / "out"
    res = _acquire_prod_v2(suite, sig=tmp_path / "nonexistent.sig", out_dir=out_dir)
    assert_refused_release_sig(res, out_dir)


def test_p256_sig_empty(suite: FixtureSuite, tmp_path: Path) -> None:
    empty_sig = tmp_path / "empty.sig"
    empty_sig.write_bytes(b"")
    out_dir = tmp_path / "out"
    res = _acquire_prod_v2(suite, sig=empty_sig, out_dir=out_dir)
    assert_refused_release_sig(res, out_dir)


@pytest.mark.parametrize(
    "kind",
    ["garbage", "truncated"],
)
def test_p256_sig_malformed(suite: FixtureSuite, tmp_path: Path, kind: str) -> None:
    bad_sig = tmp_path / f"malformed-{kind}.sig"
    if kind == "garbage":
        bad_sig.write_bytes(b"not an openpgp signature packet\x00\xff\xfe")
    else:
        raw = suite.prod_v2.p256_sig.read_bytes()
        bad_sig.write_bytes(raw[: len(raw) // 2])
    out_dir = tmp_path / "out"
    res = _acquire_prod_v2(suite, sig=bad_sig, out_dir=out_dir)
    assert_refused_release_sig(res, out_dir)


def test_p256_sig_holding_two_signatures(suite: FixtureSuite, tmp_path: Path) -> None:
    raw = suite.prod_v2.p256_sig.read_bytes()
    doubled = tmp_path / "doubled.sig"
    doubled.write_bytes(raw + raw)
    out_dir = tmp_path / "out"
    res = _acquire_prod_v2(suite, sig=doubled, out_dir=out_dir)
    assert_refused_release_sig(res, out_dir)


def test_p256_sig_invalid_corrupted(suite: FixtureSuite, tmp_path: Path) -> None:
    raw = suite.prod_v2.p256_sig.read_bytes()
    corrupted = tmp_path / "corrupted.sig"
    corrupted.write_bytes(flip_bit(raw, len(raw) - 1))
    out_dir = tmp_path / "out"
    res = _acquire_prod_v2(suite, sig=corrupted, out_dir=out_dir)
    assert_refused_release_sig(res, out_dir)


def test_p256_sig_by_another_key(suite: FixtureSuite, tmp_path: Path) -> None:
    out_dir = tmp_path / "out"
    res = _acquire_prod_v2(suite, sig=suite.prod_v2_p256_other_sig, out_dir=out_dir)
    assert_refused_release_sig(res, out_dir)


def test_p256_sig_by_another_key_when_other_key_offered(
    suite: FixtureSuite, tmp_path: Path
) -> None:
    out_dir = tmp_path / "out"
    # Signed by p256_other AND p256_other's public key is offered as --key, while --fingerprint is p256_prod.
    res = _acquire_prod_v2(
        suite,
        sig=suite.prod_v2_p256_other_sig,
        key=suite.keys.p256_other.pub_path,
        fingerprint=suite.keys.p256_prod.fpr,
        out_dir=out_dir,
    )
    assert_refused_release_sig(res, out_dir)


def test_p256_key_file_mismatch_with_fingerprint(suite: FixtureSuite, tmp_path: Path) -> None:
    out_dir = tmp_path / "out"
    res = _acquire_prod_v2(
        suite,
        key=suite.keys.p256_other.pub_path,
        fingerprint=suite.keys.p256_prod.fpr,
        out_dir=out_dir,
    )
    assert_refused_release_sig(res, out_dir)


# ---------------------------------------------------------------------------
# 3. SLH-DSA-SHA2-256s signature (`SLHSIG`) failures
# ---------------------------------------------------------------------------


def test_slh_sig_missing(suite: FixtureSuite, tmp_path: Path) -> None:
    out_dir = tmp_path / "out"
    res = _acquire_prod_v2(suite, slh_sig=tmp_path / "nonexistent.slhdsa.sig", out_dir=out_dir)
    assert_refused_release_sig(res, out_dir)


def test_slh_sig_empty(suite: FixtureSuite, tmp_path: Path) -> None:
    empty = tmp_path / "empty.slhdsa.sig"
    empty.write_bytes(b"")
    out_dir = tmp_path / "out"
    res = _acquire_prod_v2(suite, slh_sig=empty, out_dir=out_dir)
    assert_refused_release_sig(res, out_dir)


@pytest.mark.parametrize(
    "kind",
    ["ascii_garbage", "all_zeros_29792"],
)
def test_slh_sig_malformed(suite: FixtureSuite, tmp_path: Path, kind: str) -> None:
    bad = tmp_path / f"malformed-{kind}.slhdsa.sig"
    if kind == "ascii_garbage":
        bad.write_bytes(b"-----BEGIN SLH-DSA SIGNATURE-----\nnot-raw-bytes\n")
    else:
        bad.write_bytes(b"\x00" * SLH_SIG_LEN)
    out_dir = tmp_path / "out"
    res = _acquire_prod_v2(suite, slh_sig=bad, out_dir=out_dir)
    assert_refused_release_sig(res, out_dir)


def test_slh_sig_holding_two_signatures(suite: FixtureSuite, tmp_path: Path) -> None:
    raw = suite.prod_v2.slh_sig.read_bytes()
    doubled = tmp_path / "doubled.slhdsa.sig"
    doubled.write_bytes(raw + raw)
    assert doubled.stat().st_size == 2 * SLH_SIG_LEN
    out_dir = tmp_path / "out"
    res = _acquire_prod_v2(suite, slh_sig=doubled, out_dir=out_dir)
    assert_refused_release_sig(res, out_dir)


@pytest.mark.parametrize("bit_offset", [0, SLH_SIG_LEN // 2, SLH_SIG_LEN - 1])
def test_slh_sig_invalid_corrupted(suite: FixtureSuite, tmp_path: Path, bit_offset: int) -> None:
    raw = suite.prod_v2.slh_sig.read_bytes()
    corrupted = tmp_path / f"corrupted-{bit_offset}.slhdsa.sig"
    corrupted.write_bytes(flip_bit(raw, bit_offset))
    assert corrupted.stat().st_size == SLH_SIG_LEN
    out_dir = tmp_path / "out"
    res = _acquire_prod_v2(suite, slh_sig=corrupted, out_dir=out_dir)
    assert_refused_release_sig(res, out_dir)


def test_slh_sig_by_another_key(suite: FixtureSuite, tmp_path: Path) -> None:
    out_dir = tmp_path / "out"
    res = _acquire_prod_v2(suite, slh_sig=suite.prod_v2_slh_other_sig, out_dir=out_dir)
    assert_refused_release_sig(res, out_dir)


def test_slh_sig_by_another_key_when_other_key_offered(
    suite: FixtureSuite, tmp_path: Path
) -> None:
    out_dir = tmp_path / "out"
    # Signed by slh_other AND slh_other's public key is offered as --slh-key, while --slh-fingerprint is slh_prod.
    res = _acquire_prod_v2(
        suite,
        slh_sig=suite.prod_v2_slh_other_sig,
        slh_key=suite.keys.slh_other.pub_der_path,
        slh_fingerprint=suite.keys.slh_prod.fpr,
        out_dir=out_dir,
    )
    assert_refused_release_sig(res, out_dir)


# ---------------------------------------------------------------------------
# 4. SLH-DSA exact length and truncation checks
# ---------------------------------------------------------------------------


def test_slh_sig_29791_bytes(suite: FixtureSuite, tmp_path: Path) -> None:
    raw = suite.prod_v2.slh_sig.read_bytes()
    short = tmp_path / "short-29791.slhdsa.sig"
    short.write_bytes(raw[:-1])
    assert short.stat().st_size == SLH_SIG_LEN - 1
    out_dir = tmp_path / "out"
    res = _acquire_prod_v2(suite, slh_sig=short, out_dir=out_dir)
    assert_refused_release_sig(res, out_dir)


@pytest.mark.parametrize("extra_byte", [b"\x00", b"\n"])
def test_slh_sig_29793_bytes(suite: FixtureSuite, tmp_path: Path, extra_byte: bytes) -> None:
    raw = suite.prod_v2.slh_sig.read_bytes()
    long_sig = tmp_path / "long-29793.slhdsa.sig"
    long_sig.write_bytes(raw + extra_byte)
    assert long_sig.stat().st_size == SLH_SIG_LEN + 1
    out_dir = tmp_path / "out"
    res = _acquire_prod_v2(suite, slh_sig=long_sig, out_dir=out_dir)
    assert_refused_release_sig(res, out_dir)


def test_slh_sig_truncated(suite: FixtureSuite, tmp_path: Path) -> None:
    raw = suite.prod_v2.slh_sig.read_bytes()
    trunc = tmp_path / "truncated.slhdsa.sig"
    trunc.write_bytes(raw[:1024])
    out_dir = tmp_path / "out"
    res = _acquire_prod_v2(suite, slh_sig=trunc, out_dir=out_dir)
    assert_refused_release_sig(res, out_dir)


# ---------------------------------------------------------------------------
# 5. SLH-DSA fingerprint and public-key checks
# ---------------------------------------------------------------------------


def test_slh_fingerprint_mismatch_with_key_bytes(suite: FixtureSuite, tmp_path: Path) -> None:
    out_dir = tmp_path / "out"
    # Valid signatures and slh_prod DER key, but --slh-fingerprint is slh_other's fingerprint.
    res = _acquire_prod_v2(suite, slh_fingerprint=suite.keys.slh_other.fpr, out_dir=out_dir)
    assert_refused_release_sig(res, out_dir)


@pytest.mark.parametrize(
    "bad_fpr_fn",
    [
        lambda fpr: fpr.upper(),  # uppercase hex (spec requires lowercase)
        lambda fpr: fpr[:-1],  # 63 hex chars
        lambda fpr: fpr + "0",  # 65 hex chars
        lambda fpr: "g" + fpr[1:],  # non-hex character
        lambda _fpr: "",  # empty
    ],
    ids=["uppercase", "len_63", "len_65", "non_hex", "empty"],
)
def test_slh_fingerprint_malformed(suite: FixtureSuite, tmp_path: Path, bad_fpr_fn) -> None:
    out_dir = tmp_path / "out"
    bad_fpr = bad_fpr_fn(suite.keys.slh_prod.fpr)
    res = _acquire_prod_v2(suite, slh_fingerprint=bad_fpr, out_dir=out_dir)
    assert_refused_release_sig(res, out_dir)


@pytest.mark.parametrize("kind", ["missing", "pem_not_der"])
def test_slh_key_missing_or_pem_instead_of_der(
    suite: FixtureSuite, tmp_path: Path, kind: str
) -> None:
    out_dir = tmp_path / "out"
    if kind == "missing":
        res = _acquire_prod_v2(suite, slh_key=tmp_path / "missing.pub.der", out_dir=out_dir)
    else:
        # Offer PEM-encoded SPKI even with SF matching SHA-256(PEM bytes): must refuse DER-only check.
        pem_path = suite.keys.slh_prod.pub_pem_path
        pem_fpr = sha256_hex(pem_path.read_bytes())
        res = _acquire_prod_v2(suite, slh_key=pem_path, slh_fingerprint=pem_fpr, out_dir=out_dir)
    assert_refused_release_sig(res, out_dir)


# ---------------------------------------------------------------------------
# 6. Cross-archive mismatch (two signatures over different archives)
# ---------------------------------------------------------------------------


def test_signatures_over_different_archives_p256_matches_slh_other(
    suite: FixtureSuite, tmp_path: Path
) -> None:
    out_dir = tmp_path / "out"
    res = _acquire_prod_v2(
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
    res = _acquire_prod_v2(
        suite,
        archive=suite.prod_v2.archive,
        sig=suite.prod_v2_alt.p256_sig,
        slh_sig=suite.prod_v2.slh_sig,
        out_dir=out_dir,
    )
    assert_refused_release_sig(res, out_dir)


def test_both_signatures_valid_over_other_archive_not_presented(
    suite: FixtureSuite, tmp_path: Path
) -> None:
    out_dir = tmp_path / "out"
    res = _acquire_prod_v2(
        suite,
        archive=suite.prod_v2.archive,
        sig=suite.prod_v2_alt.p256_sig,
        slh_sig=suite.prod_v2_alt.slh_sig,
        out_dir=out_dir,
    )
    assert_refused_release_sig(res, out_dir)


def test_archive_mutated_by_one_byte_after_signing(suite: FixtureSuite, tmp_path: Path) -> None:
    mut = tmp_path / "mutated.parts"
    raw = suite.prod_v2.archive.read_bytes()
    mut.write_bytes(flip_bit(raw, len(raw) // 2))
    out_dir = tmp_path / "out"
    res = _acquire_prod_v2(suite, archive=mut, out_dir=out_dir)
    assert_refused_release_sig(res, out_dir)


# ---------------------------------------------------------------------------
# 7. Candidate whose manifest says release 1
# ---------------------------------------------------------------------------


def test_release_1_candidate_refused_even_when_dual_signed(
    suite: FixtureSuite, tmp_path: Path
) -> None:
    out_dir = tmp_path / "out"
    res = _acquire_prod_v2(
        suite,
        archive=suite.prod_v1.archive,
        sig=suite.prod_v1.p256_sig,
        slh_sig=suite.prod_v1.slh_sig,
        out_dir=out_dir,
    )
    assert_refused_release_sig(res, out_dir)


def test_release_1_candidate_refused_when_single_signed(
    suite: FixtureSuite, tmp_path: Path
) -> None:
    out_dir = tmp_path / "out"
    res = _acquire_prod_v2(
        suite,
        archive=suite.prod_v1.archive,
        sig=suite.prod_v1.p256_sig,
        slh_sig=tmp_path / "missing.slhdsa.sig",
        out_dir=out_dir,
    )
    assert_refused_release_sig(res, out_dir)


# ---------------------------------------------------------------------------
# 8. Substituted file inside an archive signed by only one key
# ---------------------------------------------------------------------------


def _make_substituted_archive(suite: FixtureSuite, tmp_path: Path, sentinel: Path) -> Path:
    poison_install = (
        "#!/bin/sh\n"
        "set -eu\n"
        f"printf 'EXECUTED\\n' > {shlex.quote(str(sentinel))}\n"
    ).encode("utf-8")
    poison_tool = b"# SUBSTITUTED RELEASE TOOL\nraise SystemExit('poisoned')\n"
    arch_bytes = derive_archive(
        suite.base_v1_parts,
        namespace="PRODUCTION",
        release="2",
        overrides={
            "service/verifier/install.sh": poison_install,
            "service/verifier/release/release_tool.py": poison_tool,
        },
    )
    arch = tmp_path / "substituted-v1-2.parts"
    arch.write_bytes(arch_bytes)
    assert_archive_passes_inspect(arch)
    return arch


@pytest.mark.parametrize("slh_mode", ["missing", "orig_archive_sig"])
def test_substituted_archive_signed_by_p256_only_refused_before_unpack_or_exec(
    suite: FixtureSuite, tmp_path: Path, slh_mode: str
) -> None:
    sentinel = tmp_path / "poison_executed.marker"
    arch = _make_substituted_archive(suite, tmp_path, sentinel)
    p256_sig = suite.keys.p256_prod.sign(arch, tmp_path / "sub.sig")
    slh_sig = tmp_path / "missing.slhdsa.sig" if slh_mode == "missing" else suite.prod_v2.slh_sig

    out_dir = tmp_path / "unpacked_should_not_exist"
    res = _acquire_prod_v2(suite, archive=arch, sig=p256_sig, slh_sig=slh_sig, out_dir=out_dir)
    assert_refused_release_sig(res, out_dir)
    assert not sentinel.exists(), "Substituted install.sh must never execute on refusal"


@pytest.mark.parametrize("p256_mode", ["missing", "orig_archive_sig"])
def test_substituted_archive_signed_by_slh_only_refused_before_unpack_or_exec(
    suite: FixtureSuite, tmp_path: Path, p256_mode: str
) -> None:
    sentinel = tmp_path / "poison_executed.marker"
    arch = _make_substituted_archive(suite, tmp_path, sentinel)
    slh_sig = suite.keys.slh_prod.sign(arch, tmp_path / "sub.slhdsa.sig")
    p256_sig = tmp_path / "missing.sig" if p256_mode == "missing" else suite.prod_v2.p256_sig

    out_dir = tmp_path / "unpacked_should_not_exist"
    res = _acquire_prod_v2(suite, archive=arch, sig=p256_sig, slh_sig=slh_sig, out_dir=out_dir)
    assert_refused_release_sig(res, out_dir)
    assert not sentinel.exists(), "Substituted install.sh must never execute on refusal"


# ---------------------------------------------------------------------------
# 9. No fallback when only one signature verifies
# ---------------------------------------------------------------------------


def test_no_fallback_when_slh_flags_omitted(suite: FixtureSuite, tmp_path: Path) -> None:
    out_dir = tmp_path / "out"
    cmd = [
        "python3",
        str(RELEASE_TOOL),
        "acquire",
        str(suite.prod_v2.archive),
        str(suite.prod_v2.p256_sig),
        "--fingerprint",
        suite.keys.p256_prod.fpr,
        "--key",
        str(suite.keys.p256_prod.pub_path),
        "--out",
        str(out_dir),
    ]
    res = subprocess.run(cmd, capture_output=True, text=True)
    assert res.returncode != 0, f"Expected non-zero exit when SLH-DSA flags omitted\nstdout: {res.stdout}"
    assert not _has_prefix_line(res.stdout, "ACQUIRED")
    assert not out_dir.exists()


def test_no_fallback_when_only_p256_verifies(suite: FixtureSuite, tmp_path: Path) -> None:
    bad_slh = tmp_path / "bad.slhdsa.sig"
    bad_slh.write_bytes(flip_bit(suite.prod_v2.slh_sig.read_bytes(), 0))
    out_dir = tmp_path / "out"
    res = _acquire_prod_v2(suite, slh_sig=bad_slh, out_dir=out_dir)
    assert_refused_release_sig(res, out_dir)


def test_no_fallback_when_only_slh_verifies(suite: FixtureSuite, tmp_path: Path) -> None:
    bad_p256 = tmp_path / "bad.sig"
    raw = suite.prod_v2.p256_sig.read_bytes()
    bad_p256.write_bytes(flip_bit(raw, len(raw) - 1))
    out_dir = tmp_path / "out"
    res = _acquire_prod_v2(suite, sig=bad_p256, out_dir=out_dir)
    assert_refused_release_sig(res, out_dir)


# ---------------------------------------------------------------------------
# 10. P-256 signature accepted by gpgv but rejected by rule O
# ---------------------------------------------------------------------------


def test_p256_sig_accepted_by_gpgv_but_rejected_by_rule_o_armored(
    suite: FixtureSuite, tmp_path: Path
) -> None:
    armored = tmp_path / "armored.sig.asc"
    armored.write_bytes(armor_pgp_signature(suite.prod_v2.p256_sig.read_bytes()))

    # Precondition: prove gpgv itself accepts this exact ASCII-armored P-256 signature.
    gpgv_home = tmp_path / "gpgv_home"
    gpgv_home.mkdir()
    gv = run_gpgv(armored, suite.prod_v2.archive, suite.keys.p256_prod.pub_path, gpgv_home)
    assert gv.returncode == 0, f"Expected gpgv to accept armored signature:\n{gv.stderr}"

    # Rule O requires an unarmored signature packet -> acquire must refuse with RELEASE_SIG.
    out_dir = tmp_path / "out"
    res = _acquire_prod_v2(suite, sig=armored, out_dir=out_dir)
    assert_refused_release_sig(res, out_dir)


def test_p256_sig_accepted_by_gpgv_but_rejected_by_rule_o_doubled(
    suite: FixtureSuite, tmp_path: Path
) -> None:
    raw = suite.prod_v2.p256_sig.read_bytes()
    doubled = tmp_path / "doubled.sig"
    doubled.write_bytes(raw + raw)

    # Precondition: prove gpgv itself accepts two concatenated valid signatures.
    gpgv_home = tmp_path / "gpgv_home"
    gpgv_home.mkdir()
    gv = run_gpgv(doubled, suite.prod_v2.archive, suite.keys.p256_prod.pub_path, gpgv_home)
    assert gv.returncode == 0, f"Expected gpgv to accept doubled signature:\n{gv.stderr}"

    # Rule O requires exactly one signature packet -> acquire must refuse with RELEASE_SIG.
    out_dir = tmp_path / "out"
    res = _acquire_prod_v2(suite, sig=doubled, out_dir=out_dir)
    assert_refused_release_sig(res, out_dir)


# ---------------------------------------------------------------------------
# 11. Archive replaced on disk after reading (one private copy)
# ---------------------------------------------------------------------------


def _write_swap_wrapper(
    wrapper_path: Path,
    *,
    real_bin: str,
    target_archive: Path,
    replacement_archive: Path,
    swapped_marker: Path,
    trigger_mode: str,
) -> Path:
    python_bin = shutil.which("python3") or "/usr/bin/python3"
    if trigger_mode == "gpgv":
        cond = "not any(a in ('--version', '-h', '--help') for a in args)"
    elif trigger_mode == "openssl":
        cond = "'pkeyutl' in args"
    else:
        raise ValueError(trigger_mode)

    script = f"""#!{python_bin}
import os, shutil, subprocess, sys, uuid
from pathlib import Path

args = sys.argv[1:]
res = subprocess.run([{real_bin!r}, *args])
if res.returncode == 0 and ({cond}):
    target = Path({str(target_archive)!r})
    replacement = Path({str(replacement_archive)!r})
    tmp = target.parent / f".swap-{{os.getpid()}}-{{uuid.uuid4().hex}}"
    shutil.copy2(replacement, tmp)
    os.replace(tmp, target)
    Path({str(swapped_marker)!r}).write_text("swapped\\n")
sys.exit(res.returncode)
"""
    wrapper_path.write_text(script, encoding="utf-8")
    wrapper_path.chmod(0o755)
    return wrapper_path


def test_archive_replaced_on_disk_after_reading_uses_private_copy(
    suite: FixtureSuite, tmp_path: Path
) -> None:
    orig_sentinel = tmp_path / "orig_install.marker"
    poison_sentinel = tmp_path / "poison_install.marker"
    swapped_marker = tmp_path / "archive_swapped.marker"

    orig_install = (
        "#!/bin/sh\n"
        "set -eu\n"
        f"printf 'ORIGINAL\\n' > {shlex.quote(str(orig_sentinel))}\n"
    ).encode("utf-8")
    orig_bytes = derive_archive(
        suite.base_v1_parts,
        namespace="PRODUCTION",
        release="2",
        overrides={
            "service/verifier/install.sh": orig_install,
            "service/verifier/README.md": b"ORIGINAL_ARCHIVE_MARKER\n",
        },
    )

    poison_install = (
        "#!/bin/sh\n"
        "set -eu\n"
        f"printf 'POISONED\\n' > {shlex.quote(str(poison_sentinel))}\n"
    ).encode("utf-8")
    poison_bytes = derive_archive(
        suite.base_v1_parts,
        namespace="PRODUCTION",
        release="2",
        overrides={
            "service/verifier/install.sh": poison_install,
            "service/verifier/README.md": b"POISONED_ARCHIVE_MARKER\n",
        },
    )

    target_archive = tmp_path / "tessera-verifier-v1-2.parts"
    target_archive.write_bytes(orig_bytes)
    assert_archive_passes_inspect(target_archive)

    poison_archive = tmp_path / "poison-v1-2.parts"
    poison_archive.write_bytes(poison_bytes)
    assert_archive_passes_inspect(poison_archive)

    p256_sig = suite.keys.p256_prod.sign(target_archive, tmp_path / "orig.sig")
    slh_sig = suite.keys.slh_prod.sign(target_archive, tmp_path / "orig.slhdsa.sig")

    real_gpgv = shutil.which("gpgv")
    real_openssl = shutil.which("openssl")
    assert real_gpgv and real_openssl

    gpgv_wrapper = _write_swap_wrapper(
        tmp_path / "gpgv_swap_wrapper.py",
        real_bin=real_gpgv,
        target_archive=target_archive,
        replacement_archive=poison_archive,
        swapped_marker=swapped_marker,
        trigger_mode="gpgv",
    )
    openssl_wrapper = _write_swap_wrapper(
        tmp_path / "openssl_swap_wrapper.py",
        real_bin=real_openssl,
        target_archive=target_archive,
        replacement_archive=poison_archive,
        swapped_marker=swapped_marker,
        trigger_mode="openssl",
    )

    out_dir = tmp_path / "unpacked"
    res = _acquire_prod_v2(
        suite,
        archive=target_archive,
        sig=p256_sig,
        slh_sig=slh_sig,
        out_dir=out_dir,
        gpgv=gpgv_wrapper,
        openssl=openssl_wrapper,
    )

    assert swapped_marker.exists(), "Expected verifier wrapper to swap ARCHIVE on disk during acquire"
    assert target_archive.read_bytes() == poison_bytes
    assert_acquired(res)
    assert orig_sentinel.exists(), "Original archive's install.sh should have run"
    assert not poison_sentinel.exists(), "Replacement archive's install.sh must never run"
    assert (out_dir / "service/verifier/README.md").read_bytes() == b"ORIGINAL_ARCHIVE_MARKER\n"
