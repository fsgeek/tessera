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


def run(tmp_path, osrel=TAILS, files=FILES, step="platform", stub="", arg=str(TOOL)):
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
    return subprocess.run(["bash", str(p), step, arg], capture_output=True, text=True)


def test_identifies_tails_and_image(tmp_path):
    r = run(tmp_path)
    manifest = "".join("%s  ./%s\n" % (hashlib.sha256(FILES[n]).hexdigest(), n) for n in sorted(FILES))
    h = hashlib.sha256(manifest.encode()).hexdigest()
    assert "Tails:   7.16, commit " + COMMIT in r.stdout
    assert " ".join(h[i:i + 8] for i in range(0, 64, 8)) in r.stdout
    if "OpenSSL failed" in r.stdout or "has no SLH-DSA" in r.stdout:
        pytest.skip("identified; the rest needs OpenSSL 3.5 or later")
    assert r.returncode == 0 and "==> PASS: platform" in r.stdout, r.stdout + r.stderr


@pytest.mark.parametrize("osrel", [
    None, "", TAILS.replace('ID="tails"', 'ID="debian"'), TAILS.replace('VERSION="7.16"\n', ""),
    TAILS.replace('TAILS_GIT_COMMIT="%s"\n' % COMMIT, ""), TAILS.replace('"tails"', '"ta"ils'),
    TAILS.replace("7.16", " "), TAILS.replace(COMMIT, "?"), TAILS + 'ID="tails"\n', TAILS + 'VERSION="7.17"\n',
    "ID=\n" + TAILS, 'VERSION=""\n' + TAILS, "TAILS_GIT_COMMIT=\n" + TAILS])
def test_refuses_when_not_tails(tmp_path, osrel):
    r = run(tmp_path, osrel=osrel)
    assert r.returncode == 1 and "does not identify Tails and its version" in r.stdout and "PASS" not in r.stdout


@pytest.mark.parametrize("files", [None, {}] + [{k: v for k, v in FILES.items() if k != d}
                                                for d in ("vmlinuz", "initrd.img", "filesystem.squashfs")])
def test_refuses_when_image_unidentified(tmp_path, files):
    r = run(tmp_path, files=files)
    assert r.returncode == 1 and "==> FAIL: cannot identify the image" in r.stdout and "PASS" not in r.stdout


@pytest.mark.parametrize("image", ["", "not a hash", "a" * 63])
def test_out_refuses_without_an_image(tmp_path, image):
    r = run(tmp_path, step="out", stub="\nload() { SIGNED=1; OUTDONE=; IMAGE='%s'; }\n" % image)
    assert r.returncode == 1 and "holds no image identifier" in r.stdout


def test_out_refuses_without_a_version(tmp_path):
    r = run(tmp_path, osrel="", step="out", stub="\nload() { SIGNED=1; OUTDONE=; IMAGE=%s; }\n" % ("a" * 64))
    assert r.returncode == 1 and "does not identify Tails and its version" in r.stdout


def test_a_failed_hash_ends_the_step(tmp_path):
    r = run(tmp_path, step="status", stub="\nstep_status() { hash_to X /nonexistent; echo REACHED; }\n")
    assert r.returncode == 1 and "cannot hash" in r.stdout and "REACHED" not in r.stdout


SUDO = "\nW=%s/rel; sudo() { echo \"SUDO $*\"; [ \"$1\" != tee ] || cat > %s/sudoers; }; session_checks() { fail STOP; }; offline_checks() { %s; }\n"


def test_start_makes_sudo_remember(tmp_path):
    r = run(tmp_path, step="start", arg="dryrun", stub=SUDO % (tmp_path, tmp_path, ":"))
    assert "==> FAIL: STOP" in r.stdout and "SUDO -v" in r.stdout and "SUDO -n true" in r.stdout
    assert (tmp_path / "sudoers").read_text() == "Defaults:amnesia timestamp_timeout=240\n"


def test_start_never_touches_sudoers_off_tails(tmp_path):
    r = run(tmp_path, osrel='ID="ubuntu"\n', step="start", arg="dryrun", stub=SUDO % (tmp_path, tmp_path, ":"))
    assert r.returncode == 1 and "does not identify Tails" in r.stdout
    assert "SUDO" not in r.stdout and not (tmp_path / "sudoers").exists()


def test_start_never_touches_sudoers_online(tmp_path):
    r = run(tmp_path, step="start", arg="dryrun", stub=SUDO % (tmp_path, tmp_path, "fail ONLINE"))
    assert r.returncode == 1 and "==> FAIL: ONLINE" in r.stdout
    assert "SUDO" not in r.stdout and not (tmp_path / "sudoers").exists()
