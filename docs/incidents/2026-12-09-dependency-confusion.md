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
