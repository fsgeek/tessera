"""Test session setup: the per-installation record (install.json) configures the SHA-1DC hook, as at run time.
Done at import so it precedes test-module imports that read sha1dc.available(). Without install.json the tests fail
here rather than silently running without the detector."""
from tessera_verify import install_record

install_record.load_and_apply()


# R3's gpgv pin (Codex acquire r1 H1): the release tool now refuses any gpgv that is not upstream 2.4.4 and does not
# pass its built-in known-answer check. The tests therefore run with a qualified gpgv first on PATH, without editing
# the test bodies (Gemini's black-box suite stays as written). Source, in order: $TESSERA_GPGV, else the upstream
# 2.4.4 build from service/release-vectors (work/up). Without either, the gpgv-dependent tests fail loudly.
import os as _os, pathlib as _pl, tempfile as _tf
_repo = _pl.Path(__file__).resolve().parents[3]
_up = _repo / "service/release-vectors/work/up"
_bin = _os.environ.get("TESSERA_GPGV") or (str(_up / "src/gnupg-2.4.4/g10/gpgv") if (_up / "src/gnupg-2.4.4/g10/gpgv").exists() else None)
if _bin:
    _d = _tf.mkdtemp(prefix="tessera-gpgv-")
    _w = _pl.Path(_d, "gpgv")
    _lib = _up / "inst/lib"
    _w.write_text("#!/bin/sh\n" + (f"LD_LIBRARY_PATH='{_lib}' " if _lib.exists() and not _os.environ.get("TESSERA_GPGV") else "")
                  + f"exec '{_bin}' \"$@\"\n")
    _w.chmod(0o755)
    _os.environ["PATH"] = _d + _os.pathsep + _os.environ.get("PATH", "")
