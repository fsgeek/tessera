"""first-accept.sh must stop when a hash cannot be computed (Codex closing r1, 2026-12-20; written by the steward).

`die` inside $(...) only leaves the subshell. Two failed hashes of the same file were both empty, so the tool-identity
check and the private-copy check compared "" with "" and passed. The stub fails for the named file only, every time."""
import os
import shutil

import pytest

from test_first_accept import _run_prod_v2, keys, suite  # noqa: F401  (session fixtures)


def _env(tmp_path, pattern):
    d = tmp_path / "bin"
    d.mkdir()
    stub = d / "sha256sum"
    stub.write_text("#!/bin/sh\ncase \"$(readlink /proc/self/fd/0)\" in %s) exit 1;; esac\nexec %s \"$@\"\n"
                    % (pattern, shutil.which("sha256sum")))
    stub.chmod(0o755)
    return dict(os.environ, PATH=str(d) + os.pathsep + os.environ["PATH"])


@pytest.mark.parametrize("pattern", ["*/gpgv", "*/openssl", "*/archive"])
def test_a_hash_that_always_fails_stops_the_script(suite, tmp_path, pattern):  # noqa: F811
    out = tmp_path / "out"
    r = _run_prod_v2(suite, env=_env(tmp_path, pattern), out_dir=out)
    assert r.returncode == 2, (r.returncode, r.stdout, r.stderr)
    assert r.stderr.startswith("ERROR: sha256sum failed"), r.stderr
    assert "ACCEPTED" not in r.stdout and not out.exists()


def test_the_stub_itself_changes_nothing(suite, tmp_path):  # noqa: F811
    r = _run_prod_v2(suite, env=_env(tmp_path, "*/no-such-file"))
    assert r.returncode == 0 and "ACCEPTED" in r.stdout, r.stderr
