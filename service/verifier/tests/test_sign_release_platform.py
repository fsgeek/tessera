"""sign-release.sh must identify the Tails image, and must not pass when it cannot.

The dry run of 2026-12-23 found both Tails paths wrong and `platform` printing PASS all the same. These tests run the
real functions from the script with its two path constants pointed at a fake image. Only a Tails boot can show that
the constants themselves are right."""
import hashlib, pathlib, subprocess
import pytest

SCRIPT = pathlib.Path(__file__).resolve().parents[3] / "docs/ceremony/sign-release.sh"
TOOL = pathlib.Path(__file__).resolve().parents[1] / "release/release_tool.py"
COMMIT = "bc4ea73a20cfd2dae7379890e29334fdab33cacc"
TAILS = 'NAME="Tails"\nID="tails"\nID_LIKE="debian"\nVERSION="7.16"\nTAILS_GIT_COMMIT="%s"\n' % COMMIT
FILES = {"vmlinuz": b"k", "initrd.img": b"i", "filesystem.squashfs": b"s", "Tails.module": b"m"}


def run(tmp_path, osrel=TAILS, files=FILES, step="platform", stub=""):
    live = tmp_path / "live"
    if files is not None:
        live.mkdir()
        for n, b in files.items():
            (live / n).write_bytes(b)
    if osrel is not None:
        (tmp_path / "os-release").write_text(osrel)
    s = SCRIPT.read_text()
    head, sep, tail = s.partition("# ---- dispatch ----")
    assert sep
    out = []
    for line in head.split("\n"):
        if line.startswith("LIVE="): line = "LIVE='%s'" % live
        if line.startswith("OSREL="): line = "OSREL='%s'" % (tmp_path / "os-release")
        out.append(line)
    assert sum(x.startswith(("LIVE='", "OSREL='")) for x in out) == 2
    p = tmp_path / "s.sh"
    p.write_text("\n".join(out) + stub + "\n" + sep + tail)
    return subprocess.run(["bash", str(p), step, str(TOOL)], capture_output=True, text=True)


def test_identifies_tails_and_image(tmp_path):
    r = run(tmp_path)
    if "OpenSSL failed" in r.stdout or "has no SLH-DSA" in r.stdout:
        pytest.skip("needs OpenSSL 3.5 or later")
    manifest = "".join("%s  ./%s\n" % (hashlib.sha256(FILES[n]).hexdigest(), n) for n in sorted(FILES))
    h = hashlib.sha256(manifest.encode()).hexdigest()
    assert r.returncode == 0, r.stdout + r.stderr
    assert "Tails:   7.16, commit " + COMMIT in r.stdout
    assert " ".join(h[i:i + 8] for i in range(0, 64, 8)) in r.stdout
    assert "==> PASS: platform" in r.stdout


@pytest.mark.parametrize("osrel", [
    None, "", TAILS.replace('ID="tails"', 'ID="debian"'), TAILS.replace('VERSION="7.16"\n', ""),
    TAILS.replace('TAILS_GIT_COMMIT="%s"\n' % COMMIT, "")])
def test_refuses_when_not_tails(tmp_path, osrel):
    r = run(tmp_path, osrel=osrel)
    assert r.returncode == 1 and "==> FAIL" in r.stdout and "PASS" not in r.stdout


@pytest.mark.parametrize("files", [None, {}] + [{k: v for k, v in FILES.items() if k != d}
                                                for d in ("vmlinuz", "initrd.img", "filesystem.squashfs")])
def test_refuses_when_image_unidentified(tmp_path, files):
    r = run(tmp_path, files=files)
    assert r.returncode == 1 and "==> FAIL: cannot identify the image" in r.stdout and "PASS" not in r.stdout
