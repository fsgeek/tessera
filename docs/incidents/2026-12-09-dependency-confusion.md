# 2026-12-09: dependency confusion in the issuer's test environment, caused by the steward

**What happened.** At 20:33:56Z the steward ran `uv run -q python -c "from tessera_issue import deadline …"` in
`service/issuer` to read a constant. `uv run` treats the directory as a uv project. It wrote a new `uv.lock` and
synced `.venv` to it. `pyproject.toml` lists `tessera-verify` with no source, so uv resolved it from **PyPI**, where
an **unrelated** package of that name exists ("Tessera Python SDK — broker ephemeral credentials for agent tool
calls", version 0.1.2, project URL github.com/lexagor/tessera). The sync replaced our editable verifier with it and
installed its dependencies (httpx 0.29.0, pycryptodome 4.7.0, anyio, certifi, h11, httpcore, idna,
typing_extensions). The steward's import then executed that package's `__init__.py`.

**Found** about 25 minutes later, when the issuer's tests failed with `No module named 'tessera_verify.anchors'` and
the installed `tessera_verify` turned out to contain `client.py`, `wrap.py` and `types.py`, none of them ours.

**Exposure, as far as can be told.** Read without executing: the foreign package's modules contain, at module level,
only imports, definitions and two assignments. Its client sends requests only when called, and nothing called it.
The import also loaded its dependencies' import-time code (widely used packages, versions not independently
verified). It ran as the user `tony` on wam-nuc, in a short-lived Python process. No evidence of outbound
connections was sought (there are no host-level connection logs for that minute). The production Lambdas were not
affected: packaging builds from `package.py`, which pins only `cryptography==50.0.2` and copies our own verifier.

**Remediation (done 2026-12-09):**
- Removed the untracked `service/issuer/uv.lock`. The contaminated `.venv` was moved aside, not deleted, for
  reference, to `/tmp/claude-1000/issuer-venv-quarantine-20261209`. Delete it after review.
- Rebuilt `.venv` the way it was built originally: `uv venv`, the verifier's hash-pinned
  `requirements.lock` (`--require-hashes --no-build`), `-e ../verifier --no-deps`, `-e . --no-deps`, and pytest.
  Checked: `tessera_verify` resolves to `service/verifier`; no httpx or pycryptodome; full suite green (263).
- **Prevention:** `[tool.uv.sources] tessera-verify = { path = "../verifier", editable = true }` in the
  pyproject of issuer, signer-kms, signer-gcp and watcher, so `uv` can no longer fetch it from PyPI.
- **Rule:** in `service/*`, run tests and tools with `.venv/bin/python` (DEPLOY.md), never `uv run`.

**Lesson.** The same shape as the Moonshot key leak (2026-12-02): a convenience command with side effects the
steward didn't stop to check. `uv run` is not "run Python": it resolves, locks and installs first.

**2026-12-11 (next steward):** `/tmp` is a tmpfs, so a reboot would have destroyed the quarantined venv before the
author looked. It is archived, never extracted or run, at
`~/.local/share/tessera-steward/quarantine/issuer-venv-quarantine-20261209.tar.gz` (mode 0400, 1,604 entries, SHA-256
`015fdc6abb523e7fa4dab06841a9e87cb3801bf00d0b69ada962f5d20f1c413d`). Delete it after the author has looked.

**Review of the quarantined environment, 2026-12-12 (next steward; read-only, nothing extracted was run).**
- **No local tampering.** Every third-party distribution in the venv (the foreign `tessera_verify` 0.1.2, anyio, certifi,
  h11, httpcore, httpx, idna, pycryptodome, typing_extensions) was compared file by file against its PyPI wheel, each
  wheel checked against PyPI's published SHA-256: 477 files, 0 differ. The only unlisted files are the installer's
  `bin/httpx` and `bin/idna` launchers. All versions are genuine releases of long-established projects.
- **The foreign package is inert at import.** Its 701 lines contain no environment reads, subprocess, socket, file
  access, `eval`/`exec`, encoded blobs or hard-coded URLs; `__init__` only imports and defines.
- **Timing.** Our pyproject first named `tessera-verify` publicly on 2026-10-26 (`b134cdf`); the PyPI package's first
  and only release is 2026-11-12 (homepage thetessera.xyz, github.com/lexagor/tessera). Coincidence and squatting
  can't be told apart from this; the content is benign either way.
- **Assessment:** the 12-09 exposure is low and needs no key rotation. The archive can be deleted once the author
  agrees. **The residual risk is forward:** any relying party or ayllu project that installs "tessera-verify" by
  name from PyPI gets the stranger's package, and a later release of it could be anything. Added to the release-2
  build brief; Yanantin told (its commitments register uses the name).
- **Owner (2026-12-12):** the PyPI package matches `packages/sdk-py` of github.com/lexagor/tessera (a personal account,
  2021, 28 public repos): same name, version 0.1.2 and description, prepared the day of the upload ("rename to
  tessera-verify", 2026-11-12). No PyPI provenance, so the link is circumstantial but strong. Read as a real project
  that chose the same name, not a squat on ours. Its domain is adjacent to Tessera's V2 commercial direction
  (signed receipts for AI agents; LangChain and MCP adapters): a naming and positioning question put to the author.
